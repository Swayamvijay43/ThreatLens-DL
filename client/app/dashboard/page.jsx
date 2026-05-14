"use client";
import { useEffect, useMemo, useState } from "react";
import { motion } from "motion/react";
import Footer from "../components/Footer";

const SEV_COLORS = {
  CRITICAL: "#ff4444",
  HIGH: "#f59e0b",
  MEDIUM: "#3b82f6",
  LOW: "#22c55e",
  NONE: "#6b7280",
};

const fmt = (n) => Number(n || 0).toLocaleString("en-US");

const CARD = {
  padding: 28,
  background: "linear-gradient(180deg, #141414 0%, #0c0c0c 100%)",
  border: "1px solid rgba(255,255,255,0.1)",
  borderRadius: 16,
  boxShadow: "0 16px 40px rgba(0,0,0,0.45)",
};

const LABEL = {
  fontSize: 11,
  fontWeight: 700,
  textTransform: "uppercase",
  letterSpacing: "0.1em",
  color: "#888",
};

/* ---------- Chart primitives ---------- */

function Bar({ label, value, max, color = "#db0000", delay = 0 }) {
  const w = max > 0 ? Math.max(2, Math.round((value / max) * 100)) : 0;
  return (
    <div style={{ marginBottom: 16 }}>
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
          {fmt(value)}
        </span>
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
          whileInView={{ width: `${w}%` }}
          viewport={{ once: true, amount: 0.3 }}
          transition={{ duration: 1, delay, ease: "easeOut" }}
          style={{ height: "100%", background: color, borderRadius: 999 }}
        />
      </div>
    </div>
  );
}

function YearChart({ data }) {
  const max = Math.max(...data.map((d) => d.count), 1);
  return (
    <div
      style={{
        display: "flex",
        alignItems: "flex-end",
        justifyContent: "space-around",
        height: 260,
        gap: 24,
        paddingTop: 16,
      }}
    >
      {data.map((d, i) => {
        const h = Math.round((d.count / max) * 200);
        return (
          <div
            key={d.year}
            style={{
              flex: 1,
              minWidth: 56,
              height: "100%",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "flex-end",
            }}
          >
            <div style={{ fontSize: 13, fontWeight: 700, color: "#fff", marginBottom: 8 }}>
              {fmt(d.count)}
            </div>
            <motion.div
              initial={{ height: 0 }}
              whileInView={{ height: h }}
              viewport={{ once: true, amount: 0.3 }}
              transition={{ duration: 0.8, delay: i * 0.08, ease: "easeOut" }}
              style={{
                width: "100%",
                maxWidth: 72,
                background: "linear-gradient(180deg, #db0000 0%, #831010 100%)",
                borderRadius: "8px 8px 0 0",
                boxShadow: "0 0 24px rgba(219,0,0,0.3)",
              }}
            />
            <div style={{ marginTop: 10, fontSize: 12, color: "#888" }}>
              {d.year}
            </div>
          </div>
        );
      })}
    </div>
  );
}

function Histogram({ bins, color = "#f59e0b" }) {
  const max = Math.max(...bins.map((b) => b.count), 1);
  return (
    <div
      style={{
        display: "flex",
        alignItems: "flex-end",
        height: 180,
        gap: 6,
        paddingTop: 8,
      }}
    >
      {bins.map((b, i) => {
        const h = Math.round((b.count / max) * 150);
        return (
          <div
            key={b.bin}
            style={{
              flex: 1,
              height: "100%",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "flex-end",
            }}
          >
            <motion.div
              initial={{ height: 0 }}
              whileInView={{ height: h }}
              viewport={{ once: true, amount: 0.3 }}
              transition={{ duration: 0.6, delay: i * 0.05 }}
              style={{
                width: "100%",
                background: color,
                opacity: 0.85,
                borderRadius: "4px 4px 0 0",
              }}
            />
            <div style={{ fontSize: 11, color: "#888", marginTop: 6 }}>
              {b.bin}
            </div>
          </div>
        );
      })}
    </div>
  );
}

/* ---------- Card shells ---------- */

function ChartCard({ title, subtitle, children, delay = 0 }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.45, delay }}
      data-card
      style={CARD}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: 22,
          paddingBottom: 16,
          borderBottom: "1px solid rgba(255,255,255,0.08)",
        }}
      >
        <div style={{ ...LABEL, fontSize: 13 }}>{title}</div>
        {subtitle && <div style={{ fontSize: 12, color: "#666" }}>{subtitle}</div>}
      </div>
      {children}
    </motion.div>
  );
}

function StatCard({ label, value, sub, delay }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay }}
      data-card
      style={CARD}
    >
      <div style={{ ...LABEL, marginBottom: 10 }}>{label}</div>
      <div
        style={{
          fontSize: 32,
          fontWeight: 800,
          color: "#fff",
          lineHeight: 1.1,
          fontVariantNumeric: "tabular-nums",
        }}
      >
        {value}
      </div>
      <div style={{ fontSize: 13, color: "#888", marginTop: 8 }}>{sub}</div>
    </motion.div>
  );
}

/* ---------- Page ---------- */

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const res = await fetch("http://127.0.0.1:8000/stats", { cache: "no-store" });
        const payload = await res.json().catch(() => null);
        if (cancelled) return;
        if (!res.ok) setError(payload?.error || `Request failed (${res.status})`);
        else setStats(payload);
      } catch (e) {
        if (!cancelled) setError(e?.message || "Failed to load stats");
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const derived = useMemo(() => {
    if (!stats) return null;
    const sev = stats.severity_distribution || {};
    const vt = stats.vuln_type_distribution || {};
    const cwe = stats.top_cwes || [];
    const yearly = stats.yearly_counts || {};

    const sevBars = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "NONE"]
      .map((k) => ({ label: k, value: sev[k] || 0, color: SEV_COLORS[k] }))
      .filter((b) => b.value > 0);

    const vtBars = Object.entries(vt)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10)
      .map(([label, value]) => ({ label, value }));

    const cweBars = cwe.slice(0, 10).map((c) => ({
      label: c.id,
      value: c.count,
    }));

    const years = Object.entries(yearly)
      .sort((a, b) => a[0].localeCompare(b[0]))
      .map(([year, count]) => ({ year, count }));

    const total = stats.total_cves || 0;
    const critical = sev.CRITICAL || 0;
    const high = sev.HIGH || 0;
    const criticalPct = total ? ((critical / total) * 100).toFixed(1) : "0";
    const highPct = total ? ((high / total) * 100).toFixed(1) : "0";

    const cards = [
      { label: "Total CVEs", value: fmt(total), sub: `${years.length} years indexed` },
      { label: "Critical", value: fmt(critical), sub: `${criticalPct}% of corpus` },
      { label: "High", value: fmt(high), sub: `${highPct}% of corpus` },
      {
        label: "Inference Mode",
        value: stats.model?.loaded ? "ML + Retrieval" : "Retrieval",
        sub: stats.model?.loaded ? stats.model.type : "TF-IDF over NVD",
      },
    ];

    return { sevBars, vtBars, cweBars, years, cards };
  }, [stats]);

  return (
    <>
      <section
        style={{
          minHeight: "100vh",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          padding: "120px 32px 80px",
        }}
      >
        <div style={{ width: "100%", maxWidth: 1280 }}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            style={{ marginBottom: 48 }}
          >
            <h1>
              Threat <span className="gradient-red">Dashboard</span>
            </h1>
            <p style={{ marginTop: 12, fontSize: 16 }}>
              Live analytics over the local NVD CVE corpus.
            </p>
          </motion.div>

          {loading && (
            <div data-card style={{ ...CARD, textAlign: "center" }}>
              <p>Loading dataset statistics…</p>
            </div>
          )}

          {error && !loading && (
            <div
              style={{
                padding: "16px 20px",
                borderRadius: 12,
                background: "rgba(219,0,0,0.1)",
                border: "1px solid rgba(219,0,0,0.4)",
                color: "#ff6666",
              }}
            >
              <strong>Backend unreachable.</strong> {error}
              <div style={{ fontSize: 12, color: "#888", marginTop: 6 }}>
                Start it with <code>python main.py --mode serve</code>.
              </div>
            </div>
          )}

          {derived && (
            <>
              {/* Stat cards */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                  gap: 20,
                  marginBottom: 40,
                }}
              >
                {derived.cards.map((c, i) => (
                  <StatCard key={c.label} {...c} delay={i * 0.07} />
                ))}
              </div>

              {/* Year + severity */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(420px, 1fr))",
                  gap: 20,
                  marginBottom: 40,
                }}
              >
                <ChartCard
                  title="CVEs per Year"
                  subtitle={`${derived.years.length} years`}
                  delay={0.1}
                >
                  {derived.years.length ? (
                    <YearChart data={derived.years} />
                  ) : (
                    <p style={{ fontSize: 13, color: "#888" }}>No yearly data.</p>
                  )}
                </ChartCard>

                <ChartCard
                  title="Severity Distribution"
                  subtitle={`${fmt(
                    derived.sevBars.reduce((a, b) => a + b.value, 0)
                  )} total`}
                  delay={0.15}
                >
                  {derived.sevBars.length ? (
                    (() => {
                      const max = Math.max(...derived.sevBars.map((b) => b.value));
                      return derived.sevBars.map((b, i) => (
                        <Bar
                          key={b.label}
                          label={b.label}
                          value={b.value}
                          max={max}
                          color={b.color}
                          delay={i * 0.06}
                        />
                      ));
                    })()
                  ) : (
                    <p style={{ fontSize: 13, color: "#888" }}>No severity data.</p>
                  )}
                </ChartCard>
              </div>

              {/* Vuln types + CWE */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(420px, 1fr))",
                  gap: 20,
                  marginBottom: 40,
                }}
              >
                <ChartCard
                  title="Top Vulnerability Types"
                  subtitle="rule-based"
                  delay={0.2}
                >
                  {(() => {
                    const max = Math.max(...derived.vtBars.map((b) => b.value), 1);
                    return derived.vtBars.map((b, i) => (
                      <Bar
                        key={b.label}
                        label={b.label}
                        value={b.value}
                        max={max}
                        color="#db0000"
                        delay={i * 0.04}
                      />
                    ));
                  })()}
                </ChartCard>

                <ChartCard title="Top CWE Categories" subtitle="top 10" delay={0.25}>
                  {(() => {
                    const max = Math.max(...derived.cweBars.map((b) => b.value), 1);
                    return derived.cweBars.map((b, i) => (
                      <Bar
                        key={b.label}
                        label={b.label}
                        value={b.value}
                        max={max}
                        color="#3b82f6"
                        delay={i * 0.04}
                      />
                    ));
                  })()}
                </ChartCard>
              </div>

              {/* Histogram */}
              {stats.cvss_score_histogram?.length ? (
                <div style={{ marginBottom: 40 }}>
                  <ChartCard
                    title="CVSS Base Score Histogram"
                    subtitle="bins of 1.0"
                    delay={0.3}
                  >
                    <Histogram bins={stats.cvss_score_histogram} />
                  </ChartCard>
                </div>
              ) : null}

              {/* Recent CVEs table */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.2 }}
                transition={{ duration: 0.5, delay: 0.35 }}
                data-card
                style={{ ...CARD, padding: 0, overflow: "hidden" }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    padding: "22px 28px",
                    borderBottom: "1px solid rgba(255,255,255,0.08)",
                  }}
                >
                  <div style={{ ...LABEL, fontSize: 13 }}>Recent CVEs</div>
                  <div style={{ fontSize: 12, color: "#666" }}>latest 10</div>
                </div>
                <div style={{ overflowX: "auto" }}>
                  <table
                    style={{
                      width: "100%",
                      borderCollapse: "collapse",
                      fontSize: 14,
                    }}
                  >
                    <thead>
                      <tr style={{ borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
                        {["CVE ID", "Type", "Severity", "CWE", "Published"].map((h) => (
                          <th
                            key={h}
                            style={{
                              ...LABEL,
                              padding: "14px 28px",
                              textAlign: "left",
                            }}
                          >
                            {h}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {(stats.recent_cves || []).map((c) => (
                        <tr
                          key={c.cve_id}
                          style={{ borderBottom: "1px solid rgba(255,255,255,0.04)" }}
                        >
                          <td
                            style={{
                              padding: "16px 28px",
                              color: "#fff",
                              fontWeight: 600,
                              fontFamily: "var(--font-geist-mono, monospace)",
                            }}
                          >
                            {c.cve_id}
                          </td>
                          <td style={{ padding: "16px 28px", color: "#a0a0a0" }}>
                            {c.vuln_type}
                          </td>
                          <td style={{ padding: "16px 28px" }}>
                            <span
                              style={{
                                display: "inline-flex",
                                alignItems: "center",
                                gap: 8,
                                fontSize: 13,
                                fontWeight: 600,
                                color:
                                  SEV_COLORS[String(c.cvss_severity).toUpperCase()] ||
                                  "#888",
                              }}
                            >
                              <span
                                style={{
                                  width: 8,
                                  height: 8,
                                  borderRadius: "50%",
                                  background:
                                    SEV_COLORS[String(c.cvss_severity).toUpperCase()] ||
                                    "#888",
                                }}
                              />
                              {c.cvss_severity || "—"}
                            </span>
                          </td>
                          <td
                            style={{
                              padding: "16px 28px",
                              color: "#a0a0a0",
                              fontFamily: "var(--font-geist-mono, monospace)",
                            }}
                          >
                            {c.primary_cwe}
                          </td>
                          <td style={{ padding: "16px 28px", color: "#a0a0a0" }}>
                            {(c.published || "").slice(0, 10)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </motion.div>
            </>
          )}
        </div>
      </section>
      <Footer />
    </>
  );
}
