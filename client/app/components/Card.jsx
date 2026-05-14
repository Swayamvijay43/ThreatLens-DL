"use client";
import { motion } from "motion/react";

export default function Card({ title, subtitle, icon, children, delay = 0, className = "" }) {
  return (
    <motion.div
      className={`glass-card ${className}`}
      style={{ padding: 28 }}
      initial={{ opacity: 0, y: 28 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.15 }}
      transition={{ duration: 0.55, delay, ease: "easeOut" }}
      whileHover={{ scale: 1.03 }}
    >
      {icon && (
        <div style={{
          width: 44, height: 44, borderRadius: 12,
          display: "flex", alignItems: "center", justifyContent: "center",
          background: "rgba(219,0,0,.1)", marginBottom: 16,
        }}>
          {icon}
        </div>
      )}
      {title && <div className="card-title">{title}</div>}
      {subtitle && <div className="card-desc">{subtitle}</div>}
      {children}
    </motion.div>
  );
}
