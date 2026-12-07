"use client";

import { useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Loader2,
  Search,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { api, type RagQueryResponse } from "@/lib/api";

interface SelfHealingRagConsoleProps {
  documentId: number | null;
  documentName: string;
}

const SAMPLE_QUESTIONS = [
  "What are the payment terms and late fee penalties?",
  "How is limitation of liability and indemnification structured?",
  "What are the breach notification timelines and encryption standards?",
  "What are the termination and auto-renewal notice periods?",
];

export default function SelfHealingRagConsole({
  documentId,
  documentName,
}: SelfHealingRagConsoleProps) {
  const [query, setQuery] = useState(SAMPLE_QUESTIONS[0]);
  const [enableSelfHealing, setEnableSelfHealing] = useState(true);
  const [injectHallucination, setInjectHallucination] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<RagQueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const runQuery = async (customQuery?: string, forceInject?: boolean) => {
    if (!documentId) return;
    const q = customQuery ?? query;
    const inject = forceInject ?? injectHallucination;
    setLoading(true);
    setError(null);
    try {
      const res = await api.queryRag(documentId, q, enableSelfHealing, inject);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run RAG query.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-800/80 bg-[#0b1120]/90 p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold text-white">
              Self-Healing Hybrid RAG Console
            </h2>
            <p className="text-xs text-slate-400">
              Active Corpus: <span className="font-medium text-cyan-300">{documentName}</span> •
              55% Dense + 45% BM25 + MMR (λ=0.75) + 5-Layer Guardrail
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-slate-700 bg-slate-900/80 px-3 py-1.5 text-xs text-slate-200">
              <input
                type="checkbox"
                checked={enableSelfHealing}
                onChange={(e) => setEnableSelfHealing(e.target.checked)}
                className="accent-emerald-400"
              />
              <span>5-Layer Self-Healing</span>
            </label>
            <button
              type="button"
              onClick={() => {
                setInjectHallucination(true);
                runQuery(query, true);
              }}
              disabled={loading || !documentId}
              className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/40 bg-amber-500/10 px-3 py-1.5 text-xs font-medium text-amber-300 transition hover:bg-amber-500/20 disabled:opacity-50"
            >
              <ShieldAlert className="h-3.5 w-3.5" />
              Test Hallucination Guardrail
            </button>
          </div>
        </div>

        {/* Query Bar */}
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  setInjectHallucination(false);
                  runQuery(query, false);
                }
              }}
              placeholder="Ask any question about clauses, liability, SLA, or compliance..."
              className="w-full rounded-xl border border-slate-700/80 bg-slate-950/80 py-2.5 pl-10 pr-4 text-sm text-white placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
            />
          </div>
          <button
            type="button"
            onClick={() => {
              setInjectHallucination(false);
              runQuery(query, false);
            }}
            disabled={loading || !documentId}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:opacity-90 disabled:opacity-50"
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Query & Verify
          </button>
        </div>

        {/* Quick Prompts */}
        <div className="mt-3 flex flex-wrap gap-2">
          {SAMPLE_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => {
                setQuery(q);
                setInjectHallucination(false);
                runQuery(q, false);
              }}
              className="rounded-lg border border-slate-800 bg-slate-900/60 px-2.5 py-1 text-[11px] text-slate-300 transition hover:border-cyan-500/40 hover:text-cyan-200"
            >
              {q}
            </button>
          ))}
        </div>

        {error && (
          <div className="mt-4 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-200">
            {error}
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="grid gap-6 lg:grid-cols-3">
          {/* Verified Answer & Self-Healing Trace */}
          <div className="space-y-4 lg:col-span-2">
            <div className="rounded-2xl border border-slate-800/80 bg-[#0b1120]/90 p-6">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  {result.is_grounded ? (
                    <ShieldCheck className="h-5 w-5 text-emerald-400" />
                  ) : (
                    <AlertTriangle className="h-5 w-5 text-amber-400" />
                  )}
                  <h3 className="text-sm font-semibold text-white">
                    Grounded Answer
                  </h3>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <span className="rounded-md bg-slate-800 px-2 py-1 font-mono text-cyan-300">
                    {result.retrieval_latency_ms}ms
                  </span>
                  <span
                    className={`rounded-md px-2 py-1 font-mono font-semibold ${
                      result.confidence >= 0.75
                        ? "bg-emerald-500/15 text-emerald-300"
                        : "bg-amber-500/15 text-amber-300"
                    }`}
                  >
                    Confidence: {(result.confidence * 100).toFixed(1)}%
                  </span>
                  {result.cached && (
                    <span className="rounded-md bg-violet-500/15 px-2 py-1 text-violet-300">
                      Redis/TTL Hit
                    </span>
                  )}
                </div>
              </div>

              <p className="rounded-xl border border-slate-800 bg-slate-950/70 p-4 text-sm leading-relaxed text-slate-200">
                {result.answer}
              </p>

              {/* Self-Healing Audit */}
              <div className="mt-4 rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                <div className="mb-2 flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Self-Healing Verification Trace
                  </span>
                  <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300">
                    Status: {result.self_healing.status} ({result.self_healing.iterations} iter)
                  </span>
                </div>

                <div className="grid grid-cols-3 gap-3 text-xs">
                  <div className="rounded-lg bg-slate-950/80 p-2.5">
                    <div className="text-slate-400">Confidence Before</div>
                    <div className="font-mono text-sm font-semibold text-white">
                      {(result.self_healing.confidence_before * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div className="rounded-lg bg-slate-950/80 p-2.5">
                    <div className="text-slate-400">Confidence After</div>
                    <div className="font-mono text-sm font-semibold text-emerald-300">
                      {(result.self_healing.confidence_after * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div className="rounded-lg bg-slate-950/80 p-2.5">
                    <div className="text-slate-400">Hallucinations Caught</div>
                    <div className="font-mono text-sm font-semibold text-amber-300">
                      {result.self_healing.hallucinations_detected.length}
                    </div>
                  </div>
                </div>

                {result.self_healing.hallucinations_detected.length > 0 && (
                  <div className="mt-3 space-y-2">
                    {result.self_healing.hallucinations_detected.map((issue, idx) => (
                      <div
                        key={idx}
                        className="flex items-start gap-2 rounded-lg border border-amber-500/30 bg-amber-500/10 p-2.5 text-xs text-amber-200"
                      >
                        <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-400" />
                        <div>
                          <span className="font-semibold uppercase">{issue.type}</span>:{" "}
                          {issue.description}
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {result.self_healing.hallucinations_detected.length === 0 && (
                  <div className="mt-3 flex items-center gap-2 text-xs text-emerald-300">
                    <CheckCircle2 className="h-4 w-4" />
                    <span>All 5 hallucination detection layers passed with zero anomalies.</span>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Retrieved Hybrid Chunks */}
          <div className="rounded-2xl border border-slate-800/80 bg-[#0b1120]/90 p-5">
            <h3 className="mb-3 text-sm font-semibold text-white">
              Retrieved Evidence (Hybrid + MMR)
            </h3>
            <div className="space-y-3 max-h-[440px] overflow-y-auto pr-1">
              {result.retrieved_chunks.map((chunk) => (
                <div
                  key={chunk.chunk_id}
                  className="rounded-xl border border-slate-800 bg-slate-950/70 p-3 text-xs"
                >
                  <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="truncate font-semibold text-cyan-300">
                      {chunk.section}
                    </span>
                    <span className="rounded bg-emerald-500/15 px-1.5 py-0.5 font-mono text-[10px] text-emerald-300">
                      {(chunk.retrieval_score * 100).toFixed(0)}%
                    </span>
                  </div>
                  <p className="line-clamp-4 leading-relaxed text-slate-300">
                    {chunk.content}
                  </p>
                  <div className="mt-2 flex items-center gap-3 font-mono text-[10px] text-slate-500">
                    <span>Dense: {(chunk.dense_score * 100).toFixed(0)}%</span>
                    <span>BM25: {(chunk.bm25_score * 100).toFixed(0)}%</span>
                    <span>MMR</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
