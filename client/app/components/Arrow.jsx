"use client";
import { motion } from "motion/react";

/**
 * Arrow — Animated SVG connector between architecture blocks.
 *
 * Renders a short vertical line with a pulsing arrowhead.
 * The dashed stroke animates continuously to convey data flow.
 */
export default function Arrow({ delay = 0 }) {
  return (
    <motion.div
      className="flex justify-center"
      initial={{ opacity: 0, scaleY: 0 }}
      whileInView={{ opacity: 1, scaleY: 1 }}
      viewport={{ once: true }}
      transition={{ duration: 0.4, delay, ease: "easeOut" }}
      style={{ originY: 0 }}
    >
      <svg width="24" height="40" viewBox="0 0 24 40" fill="none">
        {/* Dashed flowing line */}
        <line
          x1="12" y1="0" x2="12" y2="32"
          stroke="#db0000"
          strokeWidth="2"
          className="arrow-line"
        />
        {/* Arrowhead */}
        <polygon
          points="6,30 12,38 18,30"
          fill="#db0000"
          className="arrow-pulse"
        />
      </svg>
    </motion.div>
  );
}
