import { useState, useRef, useEffect } from "react";

const SUGGESTIONS = [
  "Where is money flowing right now?",
  "Is crypto outperforming stocks?",
  "What's happening with gold and oil?",
  "How are bonds reacting to rates?",
];

export default function CoordinatorChat() {
  const [messages, setMessages] = useState([
    { type: "a", text: "Ask me anything about global money flows. I'll route your question to the relevant domain agents." },
  ]);
  const [input, setInput]   = useState("");
  const [loading, setLoading] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function ask(question) {
    if (!question.trim() || loading) return;
    setMessages(m => [...m, { type: "q", text: question }]);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch("/api/flow/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      setMessages(m => [
        ...m,
        { type: "routed", text: `→ routed to: ${data.routed_to?.join(", ")}` },
        { type: "a", text: data.answer },
      ]);
    } catch (err) {
      setMessages(m => [...m, { type: "a", text: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  }

  function onKey(e) {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ask(input); }
  }

  return (
    <section className="chat">
      <div className="chat-messages">
        {messages.map((m, i) => (
          <div key={i} className={`chat-msg chat-msg-${m.type}`}>{m.text}</div>
        ))}
        {loading && <div className="chat-msg chat-msg-a" style={{ color: "#64748b" }}>Analyzing…</div>}
        <div ref={endRef} />
      </div>
      <div className="chat-input-row">
        <input
          className="chat-input"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={onKey}
          placeholder={SUGGESTIONS[Math.floor(Date.now() / 10000) % SUGGESTIONS.length]}
          disabled={loading}
        />
        <button className="chat-btn" onClick={() => ask(input)} disabled={loading || !input.trim()}>
          Ask
        </button>
      </div>
    </section>
  );
}
