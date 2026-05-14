"use client";

/*
 * AnimatedBackground — Full-screen vertical strips flowing left → right.
 * 150 strips × 50px = 7500px repeated across 300vw.
 * blur(12px) + opacity 0.05 keeps it cinematic.
 */

const COLORS = ["#db0000", "#000000", "#ffffff", "#564d4d", "#831010"];

export default function AnimatedBackground() {
  const strips = Array.from({ length: 150 }, (_, i) => COLORS[i % COLORS.length]);

  return (
    <div className="animated-bg" aria-hidden="true">
      <div className="strip-track">
        {strips.map((c, i) => (
          <div key={i} className="strip" style={{ backgroundColor: c }} />
        ))}
      </div>

      {/* Top-center red glow */}
      <div
        style={{
          position: "absolute",
          top: "-5%",
          left: "50%",
          transform: "translateX(-50%)",
          width: "1000px",
          height: "600px",
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(219,0,0,0.07), transparent 70%)",
        }}
      />
      {/* Bottom-right accent */}
      <div
        style={{
          position: "absolute",
          bottom: "5%",
          right: "-5%",
          width: "600px",
          height: "600px",
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(131,16,16,0.05), transparent 70%)",
        }}
      />
    </div>
  );
}
