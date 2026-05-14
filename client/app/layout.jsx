import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import Navbar from "./components/Navbar";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata = {
  title: "ThreatLens — Deep Learning for Threat Intelligence",
  description:
    "Automating CVE triage with NLP and deep learning (LSTM, CNN, BERT + NVD retrieval).",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable}`}>
      <body>
        <Navbar />
        <main style={{ position: "relative" }}>{children}</main>
      </body>
    </html>
  );
}
