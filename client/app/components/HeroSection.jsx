"use client";
import { motion } from "motion/react";
import Link from "next/link";
import ArchitectureDiagram from "./ArchitectureDiagram";

const fade = (d = 0) => ({
  initial: { opacity: 0, y: 24 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.5, delay: d, ease: "easeOut" },
});

export default function HeroSection() {
  return (
    <section className="relative flex items-center" style={{ minHeight: "100vh", paddingTop: 90, paddingBottom: 40 }}>
      <div className="page-w grid lg:grid-cols-2 items-center w-full" style={{ gap: 48 }}>

        {/* ========== LEFT ========== */}
        <div>
          {/* Badge */}
          <motion.div
            className="inline-flex items-center text-small text-muted"
            style={{
              gap: 8, padding: "6px 14px", borderRadius: 999, marginBottom: 20,
              background: "rgba(255,255,255,.04)", border: "1px solid rgba(255,255,255,.08)",
            }}
            {...fade(0)}
          >
            <span className="animate-pulse-red" style={{ width: 7, height: 7, borderRadius: "50%", background: "#db0000" }} />
            Deep Learning Powered Security
          </motion.div>

          {/* Title */}
          <motion.h1 style={{ marginBottom: 14 }} {...fade(0.08)}>
            <span className="text-white">AI-Powered</span><br />
            <span className="text-gradient-red">Threat Intelligence</span><br />
            <span className="text-muted" style={{ fontSize: 22, fontWeight: 600 }}>System</span>
          </motion.h1>

          {/* Subtitle */}
          <motion.p className="text-body text-muted" style={{ marginBottom: 16, maxWidth: 500 }} {...fade(0.15)}>
            Automating vulnerability analysis using NLP and deep learning.
            Processes CVE descriptions through LSTM, CNN, and BERT to classify
            type, predict severity, and map CWE categories in real-time.
          </motion.p>

          {/* Bullets */}
          <motion.ul style={{ marginBottom: 24, maxWidth: 500, display: "flex", flexDirection: "column", gap: 6 }} {...fade(0.22)}>
            {[
              "Ingests 126,000+ records from NVD / CVE databases",
              "NLP pipeline — cleaning, tokenization, embeddings",
              "Three DL architectures compared side-by-side",
              "Multi-task output: type, severity, CWE classification",
            ].map((t) => (
              <li key={t} className="text-small text-muted" style={{ display: "flex", alignItems: "flex-start", gap: 10 }}>
                <span style={{ marginTop: 6, width: 5, height: 5, borderRadius: "50%", background: "#db0000", flexShrink: 0 }} />
                {t}
              </li>
            ))}
          </motion.ul>

          {/* CTAs */}
          <motion.div style={{ display: "flex", flexWrap: "wrap", gap: 12, marginBottom: 28 }} {...fade(0.3)}>
            <Link href="/analyze" className="btn-primary" style={{ padding: "12px 28px" }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                <circle cx="11" cy="11" r="8" stroke="currentColor" strokeWidth="2" />
                <path d="M21 21l-4.35-4.35" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
              </svg>
              Explore System
            </Link>
            <Link href="/dashboard" className="btn-secondary" style={{ padding: "12px 28px" }}>
              Dashboard
            </Link>
          </motion.div>
        </div>

        {/* ========== RIGHT ========== */}
        <ArchitectureDiagram />
      </div>
    </section>
  );
}
