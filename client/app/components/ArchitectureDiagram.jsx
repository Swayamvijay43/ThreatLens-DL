"use client";
import * as React from "react";
import { motion } from "motion/react";

export default function ArchitectureDiagram() {
  const [health, setHealth] = React.useState(null);

  React.useEffect(() => {
    fetch("http://127.0.0.1:8000/health", { cache: "no-store" })
      .then((r) => r.json())
      .catch(() => null)
      .then(setHealth);
  }, []);
  const [health, setHealth] = React.useState(null);

  React.useEffect(() => {
    fetch("http://127.0.0.1:8000/health", { cache: "no-store" })
      .then((r) => r.json())
      .catch(() => null)
      .then(setHealth);
  }, []);

  /* ---- Neural Network layers ---- */
  const layers = [
    { label: "Input",  x: 55,  nodes: [45, 85, 125, 165, 205], color: "#999" },
    { label: "LSTM",   x: 155, nodes: [65, 125, 185],          color: "#999" },
    { label: "CNN",    x: 255, nodes: [75, 125, 175],          color: "#f59e0b" },
    { label: "BERT",   x: 355, nodes: [55, 105, 155, 205],    color: "#db0000" },
    { label: "Output", x: 455, nodes: [85, 135, 185],         color: "#22c55e" },
  ];

  const inputLabels  = ["CVE", "desc", "buf", "rce", "auth"];
  const outputLabels = ["Type", "CVSS", "CWE"];

  /* ---- Pipeline steps (compact icons) ---- */
  const steps = [
    { label: "NVD Data",     icon: "M12 2C6.48 2 2 4.24 2 7v10c0 2.76 4.48 5 10 5s10-2.24 10-5V7c0-2.76-4.48-5-10-5z" },
    { label: "Preprocess",   icon: "M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8l-6-6z" },
    { label: "Tokenize",     icon: "M16 18l6-6-6-6M8 6l-6 6 6 6" },
    { label: "DL Models",    icon: "M12 2a4 4 0 014 4v1a4 4 0 01-4 4 4 4 0 01-4-4V6a4 4 0 014-4zM6 21v-2a4 4 0 014-4h4a4 4 0 014 4v2" },
    { label: "Classify",     icon: "M9 11l3 3L22 4M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11" },
  ];

  return (
    <motion.div
      className="glass-card overflow-hidden"
      initial={{ opacity: 0, x: 30 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.6, delay: 0.2, ease: "easeOut" }}
    >
      {/* ---- Terminal header ---- */}
      <div style={{
        display: "flex", alignItems: "center", gap: 8, padding: "8px 16px",
        borderBottom: "1px solid rgba(255,255,255,.06)", background: "rgba(255,255,255,.02)",
      }}>
        <span style={{ width: 10, height: 10, borderRadius: "50%", background: "#ff5f57" }} />
        <span style={{ width: 10, height: 10, borderRadius: "50%", background: "#ffbd2e" }} />
        <span style={{ width: 10, height: 10, borderRadius: "50%", background: "#28c840" }} />
        <span className="text-muted" style={{ marginLeft: 8, fontSize: 11, fontFamily: "var(--font-mono, monospace)" }}>
          threat_intel_pipeline.py
        </span>
      </div>

      {/* ---- Pipeline strip (horizontal) ---- */}
      <div style={{
        display: "flex", alignItems: "center", justifyContent: "center",
        gap: 4, padding: "10px 12px",
        borderBottom: "1px solid rgba(255,255,255,.06)",
      }}>
        {steps.map((s, i) => (
          <div key={s.label} style={{ display: "flex", alignItems: "center", gap: 4 }}>
            <div style={{
              display: "flex", flexDirection: "column", alignItems: "center", gap: 3,
            }}>
              <div style={{
                width: 28, height: 28, borderRadius: 8,
                display: "flex", alignItems: "center", justifyContent: "center",
                background: "rgba(219,0,0,.08)", border: "1px solid rgba(219,0,0,.15)",
              }}>
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#db0000"
                  strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d={s.icon} />
                </svg>
              </div>
              <span style={{ fontSize: 9, color: "#666", whiteSpace: "nowrap" }}>{s.label}</span>
            </div>
            {i < steps.length - 1 && (
              <svg width="16" height="8" viewBox="0 0 16 8" fill="none" style={{ marginBottom: 14 }}>
                <line x1="0" y1="4" x2="10" y2="4" stroke="#db0000" strokeWidth="1" className="arrow-line" />
                <polygon points="9,1 14,4 9,7" fill="#db0000" opacity=".6" />
              </svg>
            )}
          </div>
        ))}
      </div>

      {/* ---- Neural Network SVG ---- */}
      <div style={{ padding: "8px 12px" }}>
        <svg viewBox="0 0 510 240" className="w-full h-auto">
          <defs>
            <filter id="gR"><feGaussianBlur stdDeviation="3" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
            <filter id="gG"><feGaussianBlur stdDeviation="3" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
          </defs>

          {/* Edges */}
          {layers.slice(0, -1).map((layer, li) => {
            const next = layers[li + 1];
            return layer.nodes.map((y1, ni) =>
              next.nodes.map((y2, nj) => (
                <line key={`e-${li}-${ni}-${nj}`} x1={layer.x} y1={y1} x2={next.x} y2={y2}
                  stroke={next.color} strokeWidth="0.5" strokeOpacity="0.13" className="nn-edge"
                  style={{ animationDelay: `${li * 0.3 + ni * 0.1}s` }} />
              ))
            );
          })}

          {/* Particles */}
          {[0, 1, 2, 3].map((li) => {
            const from = layers[li], to = layers[li + 1];
            return [0, 1, 2].map((pi) => (
              <circle key={`p-${li}-${pi}`} r="2" fill={to.color} opacity=".7"
                filter={to.color === "#db0000" ? "url(#gR)" : to.color === "#22c55e" ? "url(#gG)" : ""}>
                <animateMotion dur={`${2 + pi * 0.5}s`} repeatCount="indefinite"
                  begin={`${li * 0.5 + pi * 0.7}s`}
                  path={`M${from.x},${from.nodes[pi % from.nodes.length]} L${to.x},${to.nodes[pi % to.nodes.length]}`} />
              </circle>
            ));
          })}

          {/* Labels */}
          {layers.map((l) => (
            <text key={l.label} x={l.x} y={18} textAnchor="middle" fill="#fff"
              fontSize="11" fontWeight="700" fontFamily="system-ui">{l.label}</text>
          ))}

          {/* Nodes */}
          {layers.map((layer, li) =>
            layer.nodes.map((y, ni) => (
              <g key={`n-${li}-${ni}`}>
                <circle cx={layer.x} cy={y} r={li === 3 ? 9 : li === 4 ? 8 : 7}
                  fill="none" stroke={layer.color} strokeWidth="1.2" opacity=".25" />
                <circle cx={layer.x} cy={y} r={li === 3 ? 4.5 : li === 4 ? 4 : 3.5}
                  fill={layer.color} className="nn-node-circle"
                  style={{ animationDelay: `${ni * 0.4}s` }}
                  filter={layer.color === "#db0000" ? "url(#gR)" : layer.color === "#22c55e" ? "url(#gG)" : ""} />
              </g>
            ))
          )}

          {/* Input labels */}
          {layers[0].nodes.map((y, i) => (
            <text key={`il-${i}`} x={layers[0].x - 16} y={y + 3} textAnchor="end"
              fill="#555" fontSize="9" fontFamily="monospace">{inputLabels[i]}</text>
          ))}

          {/* Output labels */}
          {layers[4].nodes.map((y, i) => (
            <text key={`ol-${i}`} x={layers[4].x + 16} y={y + 3}
              fill="#22c55e" fontSize="9" fontWeight="600" fontFamily="monospace">{outputLabels[i]}</text>
          ))}

          {/* BERT attention arcs */}
          {layers[3].nodes.slice(0, -1).map((y, i) => (
            <path key={`arc-${i}`}
              d={`M${layers[3].x + 12},${y} Q${layers[3].x + 28},${(y + layers[3].nodes[i + 1]) / 2} ${layers[3].x + 12},${layers[3].nodes[i + 1]}`}
              fill="none" stroke="#db0000" strokeWidth="0.7" strokeOpacity=".18"
              strokeDasharray="3 3" className="nn-edge" />
          ))}
        </svg>
      </div>

      {/* ---- Output row ---- */}
      <div style={{
        display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8,
        padding: "10px 12px",
        borderTop: "1px solid rgba(255,255,255,.06)",
      }}>
        {[
          { name: "Vuln Type", col: "#db0000" },
          { name: "Severity",  col: "#f59e0b" },
          { name: "CWE",       col: "#22c55e" },
        ].map((o) => (
          <div key={o.name} style={{
            textAlign: "center", padding: "8px 6px", borderRadius: 10,
            background: "rgba(255,255,255,.02)", border: `1px solid ${o.col}22`,
          }}>
            <div style={{ fontSize: 10, fontWeight: 600, color: o.col, marginBottom: 2 }}>{o.name}</div>
          </div>
        ))}
      </div>

      {/* ---- Terminal footer ---- */}
      <div style={{
        padding: "8px 16px", fontSize: 11, color: "#666",
        borderTop: "1px solid rgba(255,255,255,.06)",
        background: "rgba(0,0,0,.3)", fontFamily: "var(--font-mono, monospace)",
        display: "flex", alignItems: "center", gap: 8,
      }}>
        <span
          style={{
            width: 7, height: 7, borderRadius: "50%", flexShrink: 0,
            background: health?.status === "ok" ? "#22c55e" : "#ef4444",
          }}
        />
        <span>
          {health === null
            ? "connecting to api..."
            : health.status === "ok"
            ? `api ready · models: ${health.model_type || "retrieval-only"}`
            : "api offline"}
        </span>
      </div>
    </motion.div>
  );
}
