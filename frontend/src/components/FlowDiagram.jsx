import { useEffect, useRef } from "react";
import * as d3 from "d3";

const SENTIMENT_COLOR = { bullish: "#22c55e", bearish: "#ef4444", neutral: "#475569" };
const DIR_COLOR       = { inflow: "#22c55e",  outflow: "#ef4444",  neutral: "#475569" };
const ICONS = {
  stocks:         "📈",
  crypto:         "₿",
  real_estate:    "🏠",
  commodities:    "🛢",
  bonds:          "📄",
  private_equity: "🦄",
  forex:          "💱",
  derivatives:    "⚡",
};

export default function FlowDiagram({ data }) {
  const svgRef   = useRef(null);
  const frameRef = useRef(null);

  useEffect(() => {
    if (!data || !svgRef.current) return;

    const el     = svgRef.current;
    const W      = el.clientWidth  || 800;
    const H      = el.clientHeight || 480;
    const cx     = W / 2;
    const cy     = H / 2;
    const radius = Math.min(W, H) * 0.32;

    const svg = d3.select(el);
    svg.selectAll("*").remove();

    // ── defs: glow filter + arrow marker ──────────────────────────────
    const defs = svg.append("defs");
    const filter = defs.append("filter").attr("id", "glow");
    filter.append("feGaussianBlur").attr("stdDeviation", "4").attr("result", "coloredBlur");
    const feMerge = filter.append("feMerge");
    feMerge.append("feMergeNode").attr("in", "coloredBlur");
    feMerge.append("feMergeNode").attr("in", "SourceGraphic");

    // arrow markers per direction
    ["inflow", "outflow", "neutral"].forEach(dir => {
      defs.append("marker")
        .attr("id", `arrow-${dir}`)
        .attr("viewBox", "0 -4 8 8")
        .attr("refX", 8)
        .attr("refY", 0)
        .attr("markerWidth", 6)
        .attr("markerHeight", 6)
        .attr("orient", "auto")
        .append("path")
        .attr("d", "M0,-4L8,0L0,4")
        .attr("fill", DIR_COLOR[dir])
        .attr("opacity", 0.7);
    });

    const domains = Object.keys(data).filter(k => !["error"].includes(k));

    // ── nodes ──────────────────────────────────────────────────────────
    const angleStep = (2 * Math.PI) / domains.length;
    const nodes = domains.map((d, i) => {
      const angle = angleStep * i - Math.PI / 2;
      const report = data[d] || {};
      return {
        id:        d,
        label:     d.replace(/_/g, " "),
        icon:      ICONS[d] || "•",
        x:         cx + radius * Math.cos(angle),
        y:         cy + radius * Math.sin(angle),
        flow:      report.totalFlow || 0,
        sentiment: report.sentiment || "neutral",
        direction: report.direction || "neutral",
        r:         Math.max(28, Math.min(46, 22 + Math.log1p(report.totalFlow || 0) * 4)),
      };
    });

    // center node
    const globalReport = { flow: nodes.reduce((s, n) => s + n.flow, 0) };
    nodes.unshift({ id: "market", label: "global\nmarket", icon: "⬡", x: cx, y: cy, flow: globalReport.flow, sentiment: "neutral", direction: "neutral", r: 44, isCenter: true });

    const nodeMap = Object.fromEntries(nodes.map(n => [n.id, n]));

    // ── edges (domain → market center) ────────────────────────────────
    const links = domains.map(d => ({ source: d, target: "market", direction: data[d]?.direction || "neutral", value: data[d]?.totalFlow || 0 }));

    const edgeG = svg.append("g").attr("class", "edges");
    const edgePaths = edgeG.selectAll("path")
      .data(links)
      .enter().append("path")
      .attr("d", d => {
        const s = nodeMap[d.source];
        const t = nodeMap[d.target];
        const dx = t.x - s.x, dy = t.y - s.y;
        const mx = (s.x + t.x) / 2 + dy * 0.12;
        const my = (s.y + t.y) / 2 - dx * 0.12;
        return `M${s.x},${s.y} Q${mx},${my} ${t.x},${t.y}`;
      })
      .attr("fill", "none")
      .attr("stroke", d => DIR_COLOR[d.direction])
      .attr("stroke-width", d => Math.max(1.5, Math.min(6, 1 + Math.log1p(d.value) * 0.6)))
      .attr("stroke-opacity", 0.5)
      .attr("marker-end", d => `url(#arrow-${d.direction})`);

    // ── animated money particles ───────────────────────────────────────
    const particleG = svg.append("g").attr("class", "particles");
    const particles = [];

    links.forEach((link, li) => {
      const count = Math.max(1, Math.min(6, Math.floor(link.value / 20)));
      for (let i = 0; i < count; i++) {
        particles.push({ link, li, offset: i / count, speed: 0.003 + Math.random() * 0.002 });
      }
    });

    const pDots = particleG.selectAll("circle")
      .data(particles)
      .enter().append("circle")
      .attr("r", 3)
      .attr("fill", p => DIR_COLOR[p.link.direction])
      .attr("opacity", 0.85)
      .attr("filter", "url(#glow)");

    function getPointOnPath(pathEl, t) {
      const len = pathEl.getTotalLength();
      return pathEl.getPointAtLength(len * t);
    }
    const pathEls = edgePaths.nodes();

    function tick() {
      particles.forEach(p => {
        p.offset = (p.offset + p.speed) % 1;
        const pt = getPointOnPath(pathEls[p.li], p.offset);
        p.cx = pt.x;
        p.cy = pt.y;
      });
      pDots.attr("cx", p => p.cx).attr("cy", p => p.cy);
      frameRef.current = requestAnimationFrame(tick);
    }
    frameRef.current = requestAnimationFrame(tick);

    // ── node circles ──────────────────────────────────────────────────
    const nodeG = svg.append("g").attr("class", "nodes");
    const nodeEl = nodeG.selectAll("g")
      .data(nodes)
      .enter().append("g")
      .attr("transform", d => `translate(${d.x},${d.y})`);

    // outer glow ring for active nodes
    nodeEl.filter(d => !d.isCenter).append("circle")
      .attr("r", d => d.r + 6)
      .attr("fill", "none")
      .attr("stroke", d => SENTIMENT_COLOR[d.sentiment])
      .attr("stroke-width", 1)
      .attr("opacity", 0.25)
      .attr("filter", "url(#glow)");

    nodeEl.append("circle")
      .attr("r", d => d.r)
      .attr("fill", d => d.isCenter ? "#1e3050" : "#0f1c2e")
      .attr("stroke", d => d.isCenter ? "#6366f1" : SENTIMENT_COLOR[d.sentiment])
      .attr("stroke-width", d => d.isCenter ? 2 : 1.5);

    // icon
    nodeEl.append("text")
      .attr("text-anchor", "middle")
      .attr("dominant-baseline", "middle")
      .attr("y", -8)
      .attr("font-size", d => d.isCenter ? "16px" : "14px")
      .text(d => d.icon);

    // label
    nodeEl.each(function(d) {
      const lines = d.label.split("\n");
      const g = d3.select(this);
      lines.forEach((line, i) => {
        g.append("text")
          .attr("text-anchor", "middle")
          .attr("dominant-baseline", "middle")
          .attr("y", 6 + i * 11)
          .attr("font-size", d.isCenter ? "9px" : "9px")
          .attr("font-weight", "600")
          .attr("fill", "#94a3b8")
          .attr("font-family", "Inter, sans-serif")
          .text(line.toUpperCase());
      });
    });

    // flow label below node
    nodeEl.filter(d => !d.isCenter).append("text")
      .attr("text-anchor", "middle")
      .attr("y", d => d.r + 14)
      .attr("font-size", "10px")
      .attr("font-family", "JetBrains Mono, monospace")
      .attr("fill", d => SENTIMENT_COLOR[d.sentiment])
      .text(d => `$${d.flow >= 100 ? Math.round(d.flow) : d.flow.toFixed(1)}B`);

    return () => {
      if (frameRef.current) cancelAnimationFrame(frameRef.current);
    };
  }, [data]);

  return <svg ref={svgRef} style={{ width: "100%", height: "100%", display: "block" }} />;
}
