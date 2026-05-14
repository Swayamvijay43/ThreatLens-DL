"use client";
import { useEffect, useMemo, useState } from "react";
import { motion, AnimatePresence } from "motion/react";

const MODEL_LABELS = {
  cnn: "CNN",
  lstm: "LSTM",
  gru: "GRU",
  rcnn: "RCNN",
  textgcn: "TextGCN",
  bert: "BERT",
  securebert: "SecureBERT",
  ensemble: "Ensemble (all)",
};

const SAMPLES = [
  "A buffer overflow vulnerability in the HTTP server component of Apache 2.4.49 allows remote attackers to execute arbitrary code via crafted request headers.",
  "SQL injection vulnerability in the login endpoint of WordPress plugin Contact Form 7 before 5.7 allows unauthenticated attackers to extract database contents via the email parameter.",
  "Cross-site scripting (XSS) vulnerability in the search functionality of Jira Server before 8.20.3 allows remote attackers to inject arbitrary web script via the query parameter.",
  "An improper authentication vulnerability in FortiOS SSL VPN allows a remote unauthenticated attacker to gain access to the network via specially crafted HTTP requests.",
];

const SEV_COLORS = {
  CRITICAL: "#ff4444",
  HIGH: "#f59e0b",
  MEDIUM: "#3b82f6",
  LOW: "#22c55e",
  NONE: "#6b7280",
};

const pct = (x) => Math.round((Number(x) || 0) * 100);

const CARD = {
  padding: 28,
  background: "linear-gradient(180deg, #141414 0%, #0c0c0c 100%)",
  border: "1px solid rgba(255,255,255,0.1)",
  borderRadius: 16,
  boxShadow: "0 16px 40px rgba(0,0,0,0.45)",
};

const BTN_PRIMARY = {
  padding: "13px 26px",
  borderRadius: 10,
  background: "#db0000",
  color: "#fff",
  fontWeight: 700,
  fontSize: 14,
  border: "none",
  display: "inline-flex",
  alignItems: "center",
  gap: 8,
  boxShadow: "0 0 24px rgba(219,0,0,0.3)",
  cursor: "pointer",
};

const BTN_SECONDARY = {
  padding: "13px 26px",
  borderRadius: 10,
  background: "rgba(255,255,255,0.04)",
  border: "1px solid rgba(255,255,255,0.12)",
  color: "#fff",
  fontWeight: 600,
  fontSize: 14,
  cursor: "pointer",
};

function severityColor(s) {
  return SEV_COLORS[String(s || "").toUpperCase()] || "#6b7280";
}

function SeverityBadge({ value }) {
  const color = severityColor(value);
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 6,
        padding: "5px 12px",
        borderRadius: 8,
        fontSize: 12,
        fontWeight: 700,
        color,
        background: `${color}22`,
        border: `1px solid ${color}55`,
      }}
    >
      {value || "—"}
    </span>
  );
}

function ScoreBar({ label, value, color, delay }) {
  const w = Math.max(2, pct(value));
  return (
    <div style={{ marginBottom: 14 }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          fontSize: 13,
          marginBottom: 6,
        }}
      >
        <span style={{ color: "#e5e5e5" }}>{label}</span>
        <span style={{ color: "#888", fontVariantNumeric: "tabular-nums" }}>
          {w}%
        </span>
      </div>
      <div
        style={{
          width: "100%",
          height: 6,
          background: "rgba(255,255,255,0.06)",
          borderRadius: 999,
          overflow: "hidden",
        }}
      >
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${w}%` }}
          transition={{ duration: 0.9, delay, ease: "easeOut" }}
          style={{ height: "100%", background: color, borderRadius: 999 }}
        />
      </div>
    </div>
  );
}

function ScoreCard({ title, scores, accent }) {
  const sorted = useMemo(() => {
    if (!scores) return [];
    return Object.entries(scores)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6);
  }, [scores]);
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      data-card
      style={CARD}
    >
      <p
        style={{
          fontSize: 11,
          fontWeight: 700,
          textTransform: "uppercase",
          letterSpacing: "0.1em",
          color: "#888",
          marginBottom: 16,
        }}
      >
        {title}
      </p>
      {sorted.length ? (
        sorted.map(([k, v], i) => (
          <ScoreBar
            key={k}
            label={k}
            value={v}
            color={accent}
            delay={0.1 + i * 0.05}
          />
        ))
      ) : (
        <p style={{ fontSize: 13, color: "#888" }}>—</p>
      )}
    </motion.div>
  );
}

function toMarkdown(result) {
  if (!result) return "";
  const s = result.summary || {};
  const sims = result.similar_cves || [];
  const lines = [];
  lines.push("# Vulnerability Analysis Report");
  lines.push("");
  lines.push(`_Generated ${new Date(result.timestamp || Date.now()).toLocaleString()}_`);
  lines.push("");
  lines.push("## Input");
  lines.push("");
  lines.push("> " + (result.input || "").replace(/\n/g, "\n> "));
  lines.push("");
  lines.push("## Summary");
  lines.push("");
  lines.push(`- **Severity:** ${s.severity || "—"}`);
  lines.push(`- **CWE Category:** ${s.cwe || "—"}`);
  lines.push(`- **Confidence:** ${pct(s.confidence)}%`);
  lines.push(`- **Source:** ${s.source || "retrieval"}`);
  if (s.model) lines.push(`- **Model:** ${s.model}`);
  if (s.ensemble_members?.length)
    lines.push(`- **Ensemble members:** ${s.ensemble_members.join(", ")}`);
  lines.push("");
  if (sims.length) {
    lines.push(`## Top ${sims.length} Similar CVEs`);
    lines.push("");
    for (const c of sims) {
      lines.push(`### ${c.cve_id} — similarity ${c.similarity.toFixed(4)}`);
      lines.push(`- Severity: ${c.cvss_severity || "—"} (${c.cvss_score ?? "—"})`);
      lines.push(`- CWE: ${c.primary_cwe || "—"}`);
      lines.push(`- Type (rule-based): ${c.vuln_type || "—"}`);
      lines.push("");
      lines.push(`> ${(c.description || "").replace(/\n/g, " ")}`);
      lines.push("");
    }
  }
  return lines.join("\n");
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

export default function AnalyzerForm() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [modelOptions, setModelOptions] = useState([]);
  const [model, setModel] = useState("auto");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const res = await fetch("http://127.0.0.1:8000/models", { cache: "no-store" });
        if (!res.ok) return;
        const data = await res.json();
        if (cancelled) return;
        const opts = (Array.isArray(data?.options) ? data.options : []).filter(
          (o) => o !== "retrieval"
        );
        setModelOptions(opts);
        if (data?.default && data.default !== "retrieval") setModel(data.default);
      } catch {
        // backend unreachable — dropdown stays at "Auto" only
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const analyze = async () => {
    if (!text.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch("http://127.0.0.1:8000/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ description: text.trim(), model }),
      });
      const payload = await res.json().catch(() => null);
      if (!res.ok) throw new Error(payload?.error || `Request failed (${res.status})`);
      setResult(payload);
    } catch (e) {
      setError(e?.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  const loadSample = () => {
    setText(SAMPLES[Math.floor(Math.random() * SAMPLES.length)]);
    setResult(null);
    setError("");
  };

  const clear = () => {
    setText("");
    setResult(null);
    setError("");
  };

  const downloadJson = () => {
    if (!result) return;
    downloadBlob(
      new Blob([JSON.stringify(result, null, 2)], { type: "application/json" }),
      `analysis-${Date.now()}.json`
    );
  };

  const downloadMarkdown = () => {
    if (!result) return;
    downloadBlob(
      new Blob([toMarkdown(result)], { type: "text/markdown" }),
      `analysis-${Date.now()}.md`
    );
  };

  const printPdf = () => {
    if (typeof window !== "undefined") window.print();
  };

  const s = result?.summary || null;
  const scores = result?.retrieval_scores || {};
  const similar = result?.similar_cves || [];

  return (
    <div style={{ width: "100%" }}>
      {/* Input card */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        data-card
        className="no-print"
        style={{ ...CARD, marginBottom: 24 }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: 14,
          }}
        >
          <label
            htmlFor="desc"
            style={{
              fontSize: 11,
              fontWeight: 700,
              textTransform: "uppercase",
              letterSpacing: "0.1em",
              color: "#888",
            }}
          >
            CVE / Vulnerability Description
          </label>
          <span style={{ fontSize: 12, color: "#666", fontVariantNumeric: "tabular-nums" }}>
            {text.length} chars
          </span>
        </div>

        <textarea
          id="desc"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste a CVE description, e.g. 'A buffer overflow in the HTTP parser allows remote attackers to execute arbitrary code via crafted headers.'"
          rows={6}
          style={{
            width: "100%",
            minHeight: 160,
            padding: "14px 16px",
            background: "rgba(0,0,0,0.3)",
            border: "1px solid rgba(255,255,255,0.1)",
            borderRadius: 12,
            color: "#fff",
            fontSize: 15,
            lineHeight: 1.6,
            fontFamily: "inherit",
            resize: "vertical",
            outline: "none",
            transition: "border-color 0.2s",
          }}
          onFocus={(e) => (e.target.style.borderColor = "#db0000")}
          onBlur={(e) => (e.target.style.borderColor = "rgba(255,255,255,0.1)")}
        />

        <div
          style={{
            display: "flex",
            gap: 12,
            marginTop: 18,
            flexWrap: "wrap",
            alignItems: "center",
          }}
        >
          <label
            htmlFor="model-select"
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              fontSize: 12,
              color: "#888",
              fontWeight: 600,
              textTransform: "uppercase",
              letterSpacing: "0.08em",
            }}
          >
            Model
            <select
              id="model-select"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              style={{
                padding: "10px 14px",
                borderRadius: 10,
                background: "rgba(0,0,0,0.4)",
                border: "1px solid rgba(255,255,255,0.12)",
                color: "#fff",
                fontSize: 13,
                fontWeight: 600,
                fontFamily: "inherit",
                outline: "none",
                cursor: "pointer",
                minWidth: 160,
              }}
            >
              <option value="auto">Auto (default)</option>
              {modelOptions.map((opt) => (
                <option key={opt} value={opt}>
                  {MODEL_LABELS[opt] || opt.toUpperCase()}
                </option>
              ))}
            </select>
          </label>
          <button
            onClick={analyze}
            disabled={loading || !text.trim()}
            style={{
              ...BTN_PRIMARY,
              opacity: loading || !text.trim() ? 0.5 : 1,
              cursor: loading || !text.trim() ? "not-allowed" : "pointer",
            }}
          >
            {loading ? (
              <>
                <svg className="spin" width="16" height="16" viewBox="0 0 24 24" fill="none">
                  <circle
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="3"
                    strokeDasharray="31.4 31.4"
                  />
                </svg>
                Analyzing…
              </>
            ) : (
              <>⚡ Analyze</>
            )}
          </button>
          <button onClick={loadSample} style={BTN_SECONDARY}>
            Load Sample
          </button>
          {text && (
            <button
              onClick={clear}
              style={{ ...BTN_SECONDARY, marginLeft: "auto" }}
            >
              Clear
            </button>
          )}
        </div>
      </motion.div>

      {error && (
        <div
          style={{
            padding: "14px 20px",
            borderRadius: 12,
            background: "rgba(219,0,0,0.1)",
            border: "1px solid rgba(219,0,0,0.4)",
            color: "#ff6666",
            marginBottom: 24,
            fontSize: 14,
          }}
        >
          {error}
        </div>
      )}

      <AnimatePresence>
        {result && s && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.4 }}
          >
            {/* Summary */}
            <div data-card style={{ ...CARD, marginBottom: 24 }}>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: 24,
                  flexWrap: "wrap",
                  gap: 10,
                }}
              >
                <h3 style={{ fontSize: 18 }}>Analysis Result</h3>
                <span
                  style={{
                    fontSize: 11,
                    fontWeight: 700,
                    textTransform: "uppercase",
                    letterSpacing: "0.1em",
                    padding: "4px 10px",
                    borderRadius: 999,
                    background: "rgba(255,255,255,0.04)",
                    border: "1px solid rgba(255,255,255,0.1)",
                    color: "#888",
                  }}
                >
                  Source · {s.source}
                  {s.model ? ` · ${MODEL_LABELS[s.model] || s.model.toUpperCase()}` : ""}
                  {s.ensemble_members?.length
                    ? ` (${s.ensemble_members.join(" + ")})`
                    : ""}
                </span>
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
                  gap: 24,
                }}
              >
                <div>
                  <p
                    style={{
                      fontSize: 11,
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.1em",
                      color: "#888",
                      marginBottom: 8,
                    }}
                  >
                    Severity
                  </p>
                  <SeverityBadge value={s.severity} />
                </div>
                <div>
                  <p
                    style={{
                      fontSize: 11,
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.1em",
                      color: "#888",
                      marginBottom: 8,
                    }}
                  >
                    CWE Category
                  </p>
                  <p
                    style={{
                      fontSize: 20,
                      fontWeight: 700,
                      color: "#db0000",
                      fontFamily: "var(--font-geist-mono, monospace)",
                    }}
                  >
                    {s.cwe}
                  </p>
                </div>
              </div>

              <div
                style={{
                  marginTop: 28,
                  paddingTop: 20,
                  borderTop: "1px solid rgba(255,255,255,0.06)",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    fontSize: 12,
                    color: "#888",
                    marginBottom: 8,
                  }}
                >
                  <span>Overall Confidence</span>
                  <span>{pct(s.confidence)}%</span>
                </div>
                <div
                  style={{
                    width: "100%",
                    height: 8,
                    background: "rgba(255,255,255,0.06)",
                    borderRadius: 999,
                    overflow: "hidden",
                  }}
                >
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${pct(s.confidence)}%` }}
                    transition={{ duration: 1, delay: 0.3 }}
                    style={{
                      height: "100%",
                      background: "linear-gradient(90deg, #db0000, #ff4444)",
                      borderRadius: 999,
                    }}
                  />
                </div>
              </div>

              <div
                className="no-print"
                style={{ display: "flex", gap: 12, marginTop: 24, flexWrap: "wrap" }}
              >
                <button onClick={downloadJson} style={BTN_SECONDARY}>
                  Download JSON
                </button>
                <button onClick={downloadMarkdown} style={BTN_SECONDARY}>
                  Download Markdown
                </button>
                <button onClick={printPdf} style={BTN_SECONDARY}>
                  Print / Save PDF
                </button>
              </div>
            </div>

            {/* Per-task score breakdown */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
                gap: 20,
                marginBottom: 24,
              }}
            >
              <ScoreCard
                title="Severity Scores"
                scores={scores.severity}
                accent="#f59e0b"
              />
              <ScoreCard
                title="CWE Scores"
                scores={scores.cwe}
                accent="#3b82f6"
              />
            </div>

            {/* Similar CVEs */}
            <div data-card style={CARD}>
              <p
                style={{
                  fontSize: 11,
                  fontWeight: 700,
                  textTransform: "uppercase",
                  letterSpacing: "0.1em",
                  color: "#888",
                  marginBottom: 18,
                }}
              >
                Top Similar CVEs from NVD Corpus
              </p>
              <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                {similar.map((c, i) => (
                  <motion.div
                    key={c.cve_id + i}
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 0.4 + i * 0.06 }}
                    style={{
                      padding: "14px 18px",
                      background: "rgba(255,255,255,0.02)",
                      border: "1px solid rgba(255,255,255,0.06)",
                      borderRadius: 12,
                    }}
                  >
                    <div
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 12,
                        marginBottom: 8,
                        flexWrap: "wrap",
                      }}
                    >
                      <span
                        style={{
                          fontWeight: 700,
                          color: "#fff",
                          fontFamily: "var(--font-geist-mono, monospace)",
                        }}
                      >
                        {c.cve_id}
                      </span>
                      <SeverityBadge value={c.cvss_severity} />
                      <span style={{ fontSize: 12, color: "#888" }}>
                        CVSS {c.cvss_score ?? "—"}
                      </span>
                      <span style={{ fontSize: 12, color: "#888" }}>
                        {c.primary_cwe}
                      </span>
                      <span
                        style={{
                          marginLeft: "auto",
                          fontSize: 12,
                          color: "#888",
                          fontVariantNumeric: "tabular-nums",
                        }}
                      >
                        similarity {(c.similarity * 100).toFixed(1)}%
                      </span>
                    </div>
                    <p
                      style={{
                        fontSize: 13,
                        color: "#a0a0a0",
                        lineHeight: 1.55,
                      }}
                    >
                      {c.description}
                    </p>
                    <div
                      style={{
                        marginTop: 10,
                        height: 4,
                        background: "rgba(255,255,255,0.05)",
                        borderRadius: 999,
                        overflow: "hidden",
                      }}
                    >
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{
                          width: `${Math.min(100, c.similarity * 100)}%`,
                        }}
                        transition={{ duration: 0.8, delay: 0.45 + i * 0.06 }}
                        style={{
                          height: "100%",
                          background: "#db0000",
                          borderRadius: 999,
                        }}
                      />
                    </div>
                  </motion.div>
                ))}
                {!similar.length && (
                  <p style={{ fontSize: 13, color: "#888" }}>No similar CVEs found.</p>
                )}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
