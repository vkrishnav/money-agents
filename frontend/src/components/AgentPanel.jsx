const DOMAIN_LABELS = {
  stocks:         "Stocks & Equities",
  crypto:         "Crypto",
  real_estate:    "Real Estate",
  commodities:    "Commodities",
  bonds:          "Bonds / Fixed Income",
  private_equity: "Private Equity / VC",
  forex:          "Forex",
  derivatives:    "Derivatives",
};

function MoverChip({ mover }) {
  const cls =
    mover.changePct > 0 ? "mover-chip mover-up" :
    mover.changePct < 0 ? "mover-chip mover-down" :
    "mover-chip mover-flat";
  return (
    <span className={cls}>
      {mover.name} {mover.changePct > 0 ? "+" : ""}{mover.changePct.toFixed(1)}%
    </span>
  );
}

function AgentCard({ domain, report }) {
  if (!report || report.error) {
    return (
      <div className="agent-card">
        <div className="agent-card-header">
          <span className="agent-name">{DOMAIN_LABELS[domain] || domain}</span>
          <span className="sentiment-dot dot-neutral" />
        </div>
        <div className="agent-summary" style={{ color: "#ef4444" }}>
          {report?.error || "No data"}
        </div>
      </div>
    );
  }

  const dotClass =
    report.sentiment === "bullish" ? "sentiment-dot dot-bullish" :
    report.sentiment === "bearish" ? "sentiment-dot dot-bearish" :
    "sentiment-dot dot-neutral";

  const dirClass =
    report.direction === "inflow"  ? "agent-direction dir-inflow" :
    report.direction === "outflow" ? "agent-direction dir-outflow" :
    "agent-direction dir-neutral";

  return (
    <div className="agent-card">
      <div className="agent-card-header">
        <span className="agent-name">{DOMAIN_LABELS[domain] || domain}</span>
        <span className={dotClass} />
      </div>
      <div style={{ display: "flex", alignItems: "baseline", gap: 8, marginBottom: 4 }}>
        <span className="agent-flow">${report.totalFlow >= 100 ? Math.round(report.totalFlow) : report.totalFlow.toFixed(1)}B</span>
        <span className={dirClass}>{report.direction}</span>
      </div>
      <div className="agent-summary">{report.summary}</div>
      {report.topMovers?.length > 0 && (
        <div className="top-movers">
          {report.topMovers.slice(0, 4).map((m, i) => <MoverChip key={i} mover={m} />)}
        </div>
      )}
    </div>
  );
}

export default function AgentPanel({ domains }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-title">Domain Agents</div>
      {domains
        ? Object.entries(domains).map(([domain, report]) => (
            <AgentCard key={domain} domain={domain} report={report} />
          ))
        : Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="agent-card" style={{ height: 80, opacity: 0.3 }} />
          ))}
    </aside>
  );
}
