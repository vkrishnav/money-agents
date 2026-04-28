import { useState, useEffect, useRef } from "react";
import FlowDiagram      from "./components/FlowDiagram.jsx";
import AgentPanel       from "./components/AgentPanel.jsx";
import CoordinatorChat  from "./components/CoordinatorChat.jsx";

const WS_URL      = `ws://${location.host}/api/flow/stream`;
const POLL_MS     = 30_000;

export default function App() {
  const [snapshot, setSnapshot] = useState(null);
  const [wsAlive,  setWsAlive]  = useState(false);
  const wsRef = useRef(null);

  function applySnapshot(data) {
    setSnapshot(data);
  }

  // try WebSocket; fall back to polling
  useEffect(() => {
    let pollTimer;

    function startWs() {
      try {
        const ws = new WebSocket(WS_URL);
        wsRef.current = ws;
        ws.onopen    = ()   => setWsAlive(true);
        ws.onmessage = (e)  => applySnapshot(JSON.parse(e.data));
        ws.onerror   = ()   => { ws.close(); startPolling(); };
        ws.onclose   = ()   => { setWsAlive(false); startPolling(); };
      } catch {
        startPolling();
      }
    }

    async function fetchSnapshot() {
      try {
        const res = await fetch("/api/flow/snapshot");
        if (res.ok) applySnapshot(await res.json());
      } catch { /* backend not up yet */ }
    }

    function startPolling() {
      fetchSnapshot();
      pollTimer = setInterval(fetchSnapshot, POLL_MS);
    }

    // always do an immediate REST fetch so the page isn't blank
    fetchSnapshot();
    startWs();

    return () => {
      clearInterval(pollTimer);
      wsRef.current?.close();
    };
  }, []);

  const global   = snapshot?.global;
  const domains  = snapshot?.domains;
  const sentiment = global?.sentiment || "neutral";

  return (
    <div className="app">
      {/* ── Header ── */}
      <header className="header">
        <div className="header-logo">Money<span>Flow</span></div>
        <span className={`global-badge badge-${sentiment}`}>{sentiment}</span>
        {global && (
          <span style={{ fontSize: 12, color: "#94a3b8", marginLeft: 8 }}>
            ${global.totalFlow >= 100 ? Math.round(global.totalFlow) : global.totalFlow?.toFixed(1)}B total tracked
          </span>
        )}
        <div className="header-status">
          <div className="pulse" style={{ background: wsAlive ? "#22c55e" : "#f59e0b" }} />
          {wsAlive ? "live" : "polling"}
        </div>
      </header>

      {/* ── Flow diagram ── */}
      <main className="main">
        <div className="diagram-card">
          {domains ? (
            <FlowDiagram data={domains} />
          ) : (
            <div className="loading">
              <div className="spinner" /> Connecting to agents…
            </div>
          )}
        </div>
        {global?.summary && (
          <div className="global-summary">
            <strong>Coordinator: </strong>{global.summary}
          </div>
        )}
      </main>

      {/* ── Agent panel ── */}
      <AgentPanel domains={domains} />

      {/* ── Coordinator chat ── */}
      <CoordinatorChat />
    </div>
  );
}
