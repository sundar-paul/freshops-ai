import { useState } from "react";

const COLORS = {
  bg: "#0a0f1a",
  surface: "#111827",
  surfaceHover: "#1a2332",
  border: "#1e2d3d",
  borderActive: "#38bdf8",
  accent: "#38bdf8",
  accentDim: "#0c4a6e",
  green: "#34d399",
  greenDim: "#064e3b",
  amber: "#fbbf24",
  amberDim: "#78350f",
  purple: "#a78bfa",
  purpleDim: "#3b0764",
  rose: "#fb7185",
  roseDim: "#4c0519",
  text: "#e2e8f0",
  textDim: "#64748b",
  textMuted: "#475569",
};

const agents = [
  { id: "orchestrator", label: "Orchestrator", model: "Gemini 2.0 Flash", icon: "🧠", color: COLORS.accent, dimColor: COLORS.accentDim, desc: "Root agent. Classifies intent and input modality, delegates to the appropriate specialist sub-agent using ADK's native multi-agent delegation protocol.", tools: ["Sub-agent delegation (auto routing)"], x: 50, y: 18 },
  { id: "quality", label: "Quality Vision", model: "Gemini 2.0 Pro", icon: "📸", color: COLORS.green, dimColor: COLORS.greenDim, desc: "Multimodal agent. Receives shelf photos, analyzes produce freshness using Gemini Pro vision, assigns quality statuses (good/watch/markdown/remove), and triggers pricing actions.", tools: ["log_quality_assessment", "trigger_markdown", "get_markdown_rules"], x: 15, y: 42 },
  { id: "policy", label: "Policy Search", model: "Gemini 2.0 Flash", icon: "📋", color: COLORS.amber, dimColor: COLORS.amberDim, desc: "RAG agent. Queries two Vertex AI Search datastores (policy documents + product catalog) with grounded generation for accurate, cited answers.", tools: ["VertexAiSearchTool (policies)", "VertexAiSearchTool (products)"], x: 38, y: 42 },
  { id: "replenishment", label: "Replenishment", model: "Gemini 2.0 Pro", icon: "📦", color: COLORS.purple, dimColor: COLORS.purpleDim, desc: "Data reasoning agent. Synthesizes stock levels, sales velocity, waste history, weather forecasts, and day-of-week patterns to produce order recommendations.", tools: ["query_stock_levels", "get_sales_velocity", "get_waste_history", "get_weather_forecast", "Google Search (grounding)"], x: 62, y: 42 },
  { id: "reporting", label: "Reporting", model: "Gemini 2.0 Flash", icon: "📊", color: COLORS.rose, dimColor: COLORS.roseDim, desc: "Analytics agent. Aggregates operational data from BigQuery and generates structured reports with headline metrics, category breakdowns, and actionable recommendations.", tools: ["get_daily_waste_summary", "get_markdown_efficiency", "get_quality_assessment_history", "format_report"], x: 85, y: 42 },
];

const dataLayer = [
  { id: "bigquery", label: "BigQuery", icon: "🗄️", items: ["inventory.stock_levels", "sales.transactions", "operations.waste_log", "operations.quality_assessments", "operations.order_recommendations", "operations.agent_trajectory_log"], x: 20, y: 72 },
  { id: "aisearch", label: "Vertex AI Search", icon: "🔍", items: ["Policy Documents Datastore", "Product Catalog Datastore"], x: 50, y: 72 },
  { id: "gcs", label: "Cloud Storage", icon: "🪣", items: ["Policy docs bucket", "Product catalog bucket", "Shelf images bucket"], x: 80, y: 72 },
];

const monitoring = [
  { label: "Cloud Logging", desc: "Structured agent logs" },
  { label: "Cloud Trace", desc: "Distributed tracing" },
  { label: "Trajectory Log", desc: "Decision audit trail" },
  { label: "Looker Studio", desc: "Business dashboards" },
];

function AgentNode({ agent, isSelected, onSelect }) {
  const isOrch = agent.id === "orchestrator";
  return (
    <div
      onClick={() => onSelect(agent.id)}
      style={{
        position: "absolute",
        left: `${agent.x}%`,
        top: `${agent.y}%`,
        transform: "translate(-50%, -50%)",
        width: isOrch ? 220 : 170,
        background: isSelected ? agent.dimColor : COLORS.surface,
        border: `2px solid ${isSelected ? agent.color : COLORS.border}`,
        borderRadius: 16,
        padding: isOrch ? "16px 20px" : "12px 16px",
        cursor: "pointer",
        transition: "all 0.3s cubic-bezier(0.4, 0, 0.2, 1)",
        boxShadow: isSelected ? `0 0 30px ${agent.color}22, 0 0 60px ${agent.color}11` : "0 4px 20px #00000044",
        zIndex: isSelected ? 10 : 1,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
        <span style={{ fontSize: isOrch ? 22 : 18 }}>{agent.icon}</span>
        <span style={{ color: agent.color, fontWeight: 700, fontSize: isOrch ? 15 : 13, fontFamily: "'JetBrains Mono', monospace", letterSpacing: "-0.02em" }}>{agent.label}</span>
      </div>
      <div style={{ color: COLORS.textDim, fontSize: 11, fontFamily: "'JetBrains Mono', monospace" }}>{agent.model}</div>
      {isOrch && (
        <div style={{ marginTop: 8, padding: "4px 10px", background: agent.dimColor, borderRadius: 8, color: agent.color, fontSize: 10, fontWeight: 600, textAlign: "center", fontFamily: "'JetBrains Mono', monospace" }}>
          ROUTES TO SUB-AGENTS
        </div>
      )}
    </div>
  );
}

function DataNode({ node }) {
  return (
    <div style={{
      position: "absolute", left: `${node.x}%`, top: `${node.y}%`,
      transform: "translate(-50%, -50%)", width: 210,
      background: COLORS.surface, border: `1px solid ${COLORS.border}`,
      borderRadius: 12, padding: "12px 14px",
    }}>
      <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
        <span style={{ fontSize: 16 }}>{node.icon}</span>
        <span style={{ color: COLORS.text, fontWeight: 700, fontSize: 13, fontFamily: "'JetBrains Mono', monospace" }}>{node.label}</span>
      </div>
      {node.items.map((item, i) => (
        <div key={i} style={{ color: COLORS.textDim, fontSize: 10, padding: "2px 0", fontFamily: "'JetBrains Mono', monospace", borderLeft: `2px solid ${COLORS.border}`, paddingLeft: 8, marginLeft: 4 }}>{item}</div>
      ))}
    </div>
  );
}

function ConnectionLines({ selected }) {
  const orchAgent = agents[0];
  const subAgents = agents.slice(1);
  return (
    <svg style={{ position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none", zIndex: 0 }}>
      <defs>
        <marker id="arrow" viewBox="0 0 10 6" refX="9" refY="3" markerWidth="8" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 0 L 10 3 L 0 6 z" fill={COLORS.textMuted} />
        </marker>
        <marker id="arrowActive" viewBox="0 0 10 6" refX="9" refY="3" markerWidth="8" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 0 L 10 3 L 0 6 z" fill={COLORS.accent} />
        </marker>
      </defs>
      {/* Orchestrator → Sub-agents */}
      {subAgents.map((a, i) => {
        const active = selected === a.id;
        return (
          <line key={i}
            x1={`${orchAgent.x}%`} y1={`${orchAgent.y + 5}%`}
            x2={`${a.x}%`} y2={`${a.y - 5}%`}
            stroke={active ? a.color : COLORS.textMuted}
            strokeWidth={active ? 2.5 : 1}
            strokeDasharray={active ? "none" : "6,4"}
            markerEnd={active ? "url(#arrowActive)" : "url(#arrow)"}
            opacity={active ? 1 : 0.4}
            style={{ transition: "all 0.3s" }}
          />
        );
      })}
      {/* Sub-agents → Data layer */}
      {subAgents.map((a, i) => (
        <line key={`data-${i}`}
          x1={`${a.x}%`} y1={`${a.y + 6}%`}
          x2={`${a.x < 30 ? 20 : a.x < 55 ? 50 : a.x < 75 ? 50 : 80}%`}
          y2="65%"
          stroke={COLORS.textMuted} strokeWidth={1} strokeDasharray="4,6" opacity={0.25}
        />
      ))}
      {/* Frontend → Orchestrator */}
      <line x1="50%" y1="6%" x2="50%" y2="13%" stroke={COLORS.accent} strokeWidth={2} markerEnd="url(#arrowActive)" opacity={0.6} />
    </svg>
  );
}

export default function FreshOpsArchitecture() {
  const [selected, setSelected] = useState(null);
  const selectedAgent = agents.find(a => a.id === selected);

  return (
    <div style={{ background: COLORS.bg, minHeight: "100vh", fontFamily: "'Inter', system-ui, sans-serif", color: COLORS.text, padding: 0 }}>
      <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />

      {/* Header */}
      <div style={{ textAlign: "center", padding: "32px 20px 16px" }}>
        <div style={{ fontSize: 11, fontWeight: 600, letterSpacing: 3, color: COLORS.accent, fontFamily: "'JetBrains Mono', monospace", marginBottom: 8 }}>SYSTEM ARCHITECTURE</div>
        <h1 style={{ fontSize: 32, fontWeight: 700, margin: 0, background: `linear-gradient(135deg, ${COLORS.accent}, ${COLORS.green})`, WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>FreshOps AI</h1>
        <p style={{ color: COLORS.textDim, fontSize: 14, marginTop: 6 }}>Multi-Agent Fresh Produce Operations System · Google ADK · Vertex AI Agent Engine</p>
      </div>

      {/* Architecture Diagram */}
      <div style={{ position: "relative", width: "100%", maxWidth: 1100, margin: "0 auto", height: 560, padding: "0 16px" }}>
        {/* Frontend label */}
        <div style={{
          position: "absolute", left: "50%", top: "2%", transform: "translateX(-50%)",
          background: COLORS.surface, border: `1px solid ${COLORS.border}`, borderRadius: 10,
          padding: "8px 20px", fontSize: 12, fontWeight: 600, fontFamily: "'JetBrains Mono', monospace",
          color: COLORS.accent, zIndex: 2,
        }}>
          🖥️ Streamlit Frontend (Cloud Run)
        </div>

        <ConnectionLines selected={selected} />

        {agents.map(a => (
          <AgentNode key={a.id} agent={a} isSelected={selected === a.id} onSelect={setSelected} />
        ))}

        {dataLayer.map(d => (
          <DataNode key={d.id} node={d} />
        ))}

        {/* Data layer label */}
        <div style={{ position: "absolute", left: 8, top: "62%", color: COLORS.textMuted, fontSize: 10, fontWeight: 600, letterSpacing: 2, fontFamily: "'JetBrains Mono', monospace", writingMode: "vertical-rl", transform: "rotate(180deg)" }}>DATA LAYER</div>
        <div style={{ position: "absolute", left: 8, top: "37%", color: COLORS.textMuted, fontSize: 10, fontWeight: 600, letterSpacing: 2, fontFamily: "'JetBrains Mono', monospace", writingMode: "vertical-rl", transform: "rotate(180deg)" }}>AGENT LAYER</div>
      </div>

      {/* Detail Panel */}
      <div style={{ maxWidth: 1100, margin: "0 auto", padding: "0 20px 20px" }}>
        {selectedAgent ? (
          <div style={{
            background: COLORS.surface, border: `1px solid ${selectedAgent.color}33`,
            borderRadius: 16, padding: 24,
            boxShadow: `0 0 40px ${selectedAgent.color}08`,
            transition: "all 0.3s",
          }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
              <span style={{ fontSize: 28 }}>{selectedAgent.icon}</span>
              <div>
                <div style={{ fontSize: 18, fontWeight: 700, color: selectedAgent.color, fontFamily: "'JetBrains Mono', monospace" }}>{selectedAgent.label} Agent</div>
                <div style={{ fontSize: 12, color: COLORS.textDim }}>{selectedAgent.model}</div>
              </div>
            </div>
            <p style={{ color: COLORS.text, fontSize: 14, lineHeight: 1.6, marginBottom: 16 }}>{selectedAgent.desc}</p>
            <div style={{ fontSize: 11, fontWeight: 600, color: COLORS.textDim, marginBottom: 8, fontFamily: "'JetBrains Mono', monospace", letterSpacing: 1 }}>TOOLS</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {selectedAgent.tools.map((tool, i) => (
                <span key={i} style={{
                  background: selectedAgent.dimColor, color: selectedAgent.color,
                  padding: "5px 12px", borderRadius: 8, fontSize: 11, fontWeight: 600,
                  fontFamily: "'JetBrains Mono', monospace",
                  border: `1px solid ${selectedAgent.color}33`,
                }}>{tool}</span>
              ))}
            </div>
          </div>
        ) : (
          <div style={{
            background: COLORS.surface, border: `1px dashed ${COLORS.border}`,
            borderRadius: 16, padding: 24, textAlign: "center", color: COLORS.textDim, fontSize: 14,
          }}>
            Click any agent node above to see its details, model, and tools
          </div>
        )}
      </div>

      {/* Monitoring Strip */}
      <div style={{ maxWidth: 1100, margin: "0 auto", padding: "0 20px 32px" }}>
        <div style={{ fontSize: 10, fontWeight: 600, letterSpacing: 2, color: COLORS.textMuted, fontFamily: "'JetBrains Mono', monospace", marginBottom: 10 }}>MONITORING & OBSERVABILITY</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12 }}>
          {monitoring.map((m, i) => (
            <div key={i} style={{ background: COLORS.surface, border: `1px solid ${COLORS.border}`, borderRadius: 10, padding: "12px 14px" }}>
              <div style={{ fontSize: 12, fontWeight: 700, color: COLORS.text, fontFamily: "'JetBrains Mono', monospace" }}>{m.label}</div>
              <div style={{ fontSize: 11, color: COLORS.textDim, marginTop: 4 }}>{m.desc}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Tech Stack Footer */}
      <div style={{ maxWidth: 1100, margin: "0 auto", padding: "0 20px 40px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 10 }}>
          {["Google ADK", "Gemini 2.0", "Vertex AI Agent Engine", "Vertex AI Search", "BigQuery", "Cloud Storage", "Cloud Run", "Cloud Build", "Python 3.11", "Streamlit"].map((tech, i) => (
            <span key={i} style={{
              padding: "5px 14px", borderRadius: 20, fontSize: 11, fontWeight: 600,
              background: COLORS.surface, border: `1px solid ${COLORS.border}`,
              color: COLORS.textDim, fontFamily: "'JetBrains Mono', monospace",
            }}>{tech}</span>
          ))}
        </div>
      </div>
    </div>
  );
}
