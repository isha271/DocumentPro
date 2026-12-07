import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DocumentPro | Enterprise Multi-Agent Self-Healing RAG Platform",
  description:
    "AI-powered enterprise contract intelligence platform with 6 specialized agents, Hybrid DPR+BM25+MMR retrieval, and 5-layer hallucination self-healing.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-[#05080f] font-sans text-slate-100 antialiased">
        {children}
      </body>
    </html>
  );
}
