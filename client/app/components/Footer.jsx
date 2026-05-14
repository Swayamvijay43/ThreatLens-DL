import Link from "next/link";

export default function Footer() {
  return (
    <footer
      style={{
        background: "rgba(0,0,0,0.6)",
        borderTop: "1px solid rgba(255,255,255,0.06)",
        marginTop: 80,
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: 1400,
          margin: "0 auto",
          padding: "48px 32px",
          display: "flex",
          flexDirection: "column",
          gap: 24,
          alignItems: "center",
          textAlign: "center",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div
            style={{
              width: 28,
              height: 28,
              borderRadius: 8,
              background: "#db0000",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
              <path
                d="M12 2L3 7v5c0 5 4 9.6 9 10 5-.4 9-5 9-10V7l-9-5z"
                stroke="#fff"
                strokeWidth="2"
                strokeLinejoin="round"
              />
            </svg>
          </div>
          <span style={{ fontWeight: 700 }}>
            Threat<span style={{ color: "#db0000" }}> Lens</span>
          </span>
        </div>

        <div style={{ display: "flex", gap: 32, flexWrap: "wrap", justifyContent: "center" }}>
          <Link href="/" style={{ fontSize: 14, color: "#888" }}>Home</Link>
          <Link href="/dashboard" style={{ fontSize: 14, color: "#888" }}>Dashboard</Link>
          <Link href="/analyze" style={{ fontSize: 14, color: "#888" }}>Analyze</Link>
        </div>

        <p style={{ fontSize: 12, color: "#666", maxWidth: 600 }}>
          CSE Final Year Project — Applied Deep Learning for Threat Intelligence
          using NLP. Built on real NVD CVE data.
        </p>
      </div>
    </footer>
  );
}
