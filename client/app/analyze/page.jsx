import AnalyzerForm from "../components/AnalyzerForm";
import Footer from "../components/Footer";

export const metadata = {
  title: "Analyze — ThreatLens",
  description: "Paste a vulnerability description and get instant classification.",
};

export default function AnalyzePage() {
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
        <div style={{ width: "100%", maxWidth: 1100 }}>
          <header style={{ textAlign: "center", marginBottom: 48 }}>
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
                marginBottom: 16,
              }}
            >
              Vulnerability Analyzer
            </span>
            <h1 style={{ marginBottom: 16 }}>
              Analyze <span className="gradient-red">Vulnerabilities</span>
            </h1>
            <p
              style={{
                maxWidth: 620,
                margin: "0 auto",
                fontSize: 16,
                lineHeight: 1.6,
              }}
            >
              Paste any CVE or vulnerability description below. ThreatLens
              classifies it by type, severity, and CWE category — and surfaces
              the nearest matching CVEs from the NVD corpus.
            </p>
          </header>

          <AnalyzerForm />
        </div>
      </section>
      <Footer />
    </>
  );
}
