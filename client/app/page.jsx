"use client";
import Link from "next/link";
import { motion } from "motion/react";
import Footer from "./components/Footer";

const FEATURES = [
  {
    title: "Multi-task Classification",
    body: "A shared encoder with three heads predicts vulnerability type, CVSS severity, and CWE category in a single pass.",
  },
  {
    title: "Retrieval over real NVD",
    body: "Every query is compared against ~126k parsed CVE records from the NIST NVD 2.0 JSON feed using a TF-IDF index.",
  },
  {
    title: "Pluggable encoders",
    body: "LSTM, CNN, and BERT encoders sit behind the same multi-task wrapper so you can swap architectures without touching the pipeline.",
  },
];

const STEPS = [
  { num: "01", title: "Parse", body: "Load yearly nvdcve-2.0-*.json files into a unified record schema." },
  { num: "02", title: "Preprocess", body: "Clean, tokenize, and encode descriptions with rule-based labels." },
  { num: "03", title: "Train", body: "Fit a multi-task model with class-weighted cross-entropy." },
  { num: "04", title: "Serve", body: "FastAPI exposes /analyze and /stats — both power the Next.js UI." },
];

const CARD = {
  padding: 28,
  background: "linear-gradient(180deg, #141414 0%, #0c0c0c 100%)",
  border: "1px solid rgba(255,255,255,0.1)",
  borderRadius: 16,
  boxShadow: "0 12px 32px rgba(0,0,0,0.4)",
};

export default function LandingPage() {
  return (
    <>
      {/* Hero */}
      <section
        style={{
          minHeight: "100vh",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          padding: "120px 32px 80px",
          position: "relative",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            position: "absolute",
            top: "-20%",
            left: "50%",
            transform: "translateX(-50%)",
            width: 900,
            height: 600,
            borderRadius: "50%",
            background:
              "radial-gradient(circle, rgba(219,0,0,0.12), transparent 70%)",
            pointerEvents: "none",
          }}
        />

        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          style={{
            width: "100%",
            maxWidth: 920,
            textAlign: "center",
            position: "relative",
            zIndex: 1,
          }}
        >
          <span
            style={{
              display: "inline-block",
              padding: "6px 14px",
              borderRadius: 999,
              fontSize: 12,
              fontWeight: 600,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              color: "#db0000",
              background: "rgba(219,0,0,0.08)",
              border: "1px solid rgba(219,0,0,0.25)",
              marginBottom: 24,
            }}
          >
            Applied Deep Learning · NLP · Threat Intel
          </span>

          <h1 style={{ marginBottom: 20 }}>
            Automating CVE triage with{" "}
            <span className="gradient-red">deep learning</span>
          </h1>

          <p
            style={{
              fontSize: 18,
              maxWidth: 680,
              margin: "0 auto 40px",
              color: "#b0b0b0",
              lineHeight: 1.65,
            }}
          >
            ThreatLens reads plain-English vulnerability descriptions and
            classifies them by type, severity, and CWE category — using a
            multi-task model trained on real NVD data plus a TF-IDF retrieval
            index over the whole corpus.
          </p>

          <div
            style={{
              display: "flex",
              gap: 14,
              justifyContent: "center",
              flexWrap: "wrap",
            }}
          >
            <Link
              href="/analyze"
              style={{
                padding: "14px 28px",
                borderRadius: 12,
                background: "#db0000",
                color: "#fff",
                fontWeight: 700,
                fontSize: 15,
                boxShadow: "0 0 30px rgba(219,0,0,0.35)",
                display: "inline-flex",
                alignItems: "center",
                gap: 8,
              }}
            >
              Try the Analyzer →
            </Link>
            <Link
              href="/dashboard"
              style={{
                padding: "14px 28px",
                borderRadius: 12,
                background: "rgba(255,255,255,0.04)",
                border: "1px solid rgba(255,255,255,0.12)",
                color: "#fff",
                fontWeight: 700,
                fontSize: 15,
              }}
            >
              View Dashboard
            </Link>
          </div>
        </motion.div>
      </section>

      {/* Features */}
      <section
        style={{
          display: "flex",
          justifyContent: "center",
          padding: "40px 32px",
        }}
      >
        <div style={{ width: "100%", maxWidth: 1200 }}>
          <div style={{ textAlign: "center", marginBottom: 48 }}>
            <h2>What it does</h2>
            <p style={{ marginTop: 12, fontSize: 16 }}>
              Three things working together — a model, a retrieval index, and a
              thin API.
            </p>
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
              gap: 20,
            }}
          >
            {FEATURES.map((f, i) => (
              <motion.div
                key={f.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.3 }}
                transition={{ duration: 0.45, delay: i * 0.08 }}
                data-card
                style={CARD}
              >
                <h3 style={{ fontSize: 18, marginBottom: 10 }}>{f.title}</h3>
                <p style={{ fontSize: 14, lineHeight: 1.65 }}>{f.body}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Pipeline steps */}
      <section
        style={{
          display: "flex",
          justifyContent: "center",
          padding: "80px 32px 40px",
        }}
      >
        <div style={{ width: "100%", maxWidth: 1200 }}>
          <div style={{ textAlign: "center", marginBottom: 48 }}>
            <h2>The Pipeline</h2>
            <p style={{ marginTop: 12, fontSize: 16 }}>
              Four stages — from raw NVD JSON to a live analyzer.
            </p>
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))",
              gap: 20,
            }}
          >
            {STEPS.map((s, i) => (
              <motion.div
                key={s.num}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.3 }}
                transition={{ duration: 0.45, delay: i * 0.08 }}
                data-card
                style={CARD}
              >
                <div
                  style={{
                    fontSize: 12,
                    fontWeight: 700,
                    letterSpacing: "0.1em",
                    color: "#db0000",
                    marginBottom: 8,
                  }}
                >
                  {s.num}
                </div>
                <h3 style={{ fontSize: 18, marginBottom: 10 }}>{s.title}</h3>
                <p style={{ fontSize: 14, lineHeight: 1.65 }}>{s.body}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <Footer />
    </>
  );
}
