import {
  DEMO_ANALYSES,
  DEMO_AUDIT_LOGS,
  DEMO_DOCUMENTS,
  DEMO_METRICS,
  runDemoRagQuery,
} from "./demoFallback";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface DocumentItem {
  id: number;
  user_id: number;
  original_filename: string;
  file_size: number;
  page_count: number;
  document_type: string;
  version: number;
  status: string;
  progress: number;
  current_stage: string;
  upload_date: string;
}

export interface AgentTraceItem {
  agent: string;
  status: string;
  latency_ms: number;
}

export interface RiskItem {
  risk_id?: string;
  clause_id?: string;
  category: string;
  level: string;
  severity_score?: number;
  title?: string;
  description: string;
  supporting_evidence?: string;
  supporting_quote?: string;
  confidence: number;
  verification_status: string;
  recommendation: string;
}

export interface ComplianceFramework {
  framework: string;
  full_name: string;
  status: string;
  coverage_pct: number;
  recommendation: string;
}

export interface AnalysisData {
  id: number;
  document_id: number;
  analysis_type: string;
  confidence_score: number;
  overall_risk_score: number;
  hallucinations_caught: number;
  execution_time: number;
  created_at: string;
  result: {
    status: string;
    execution_time_seconds: number;
    overall_confidence: number;
    overall_risk_score: number;
    hallucinations_detected: number;
    agent_trace: AgentTraceItem[];
    extraction: {
      parties: string[];
      dates: string[];
      monetary_values: string[];
      word_count: number;
      key_clauses: Array<{
        clause_id: string;
        type: string;
        title: string;
        content: string;
      }>;
    };
    verification: {
      verified_risks: RiskItem[];
      hallucinations_detected: Array<Record<string, unknown>>;
      verification_rate: number;
    };
    compliance: {
      compliance_score: number;
      frameworks: ComplianceFramework[];
    };
    explanations: {
      executive_summary: string;
      action_items: string[];
    };
    report: {
      decision: string;
      decision_tier: string;
      executive_summary: string;
      scorecard: {
        overall_risk_score: number;
        compliance_score: number;
        grounding_confidence: number;
        clauses_analyzed: number;
        verified_risks_count: number;
        hallucinations_prevented: number;
      };
    };
  };
}

export interface RagQueryResponse {
  document_id: number;
  query: string;
  answer: string;
  confidence: number;
  hallucination_risk: string;
  is_grounded: boolean;
  requires_review: boolean;
  retrieval_latency_ms: number;
  cached: boolean;
  retrieved_chunks: Array<{
    chunk_id: number;
    section: string;
    content: string;
    retrieval_score: number;
    dense_score: number;
    bm25_score: number;
    source: string;
  }>;
  self_healing: {
    iterations: number;
    reformulated: boolean;
    reformulated_query: string | null;
    hallucinations_detected: Array<{
      type: string;
      description: string;
      severity: string;
    }>;
    confidence_before: number;
    confidence_after: number;
    status: string;
  };
}

export interface MetricsOverview {
  kpis: {
    total_documents: number;
    completed_analyses: number;
    total_risks_flagged: number;
    f1_score: number;
    hallucination_detection_rate: number;
    hallucination_leakage_rate: number;
    avg_retrieval_latency_ms: number;
    avg_processing_time_seconds: number;
    concurrent_users_tested: number;
    uptime_sla: string;
  };
  benchmarks: Array<{
    system: string;
    f1_score: number;
    precision: number;
    recall: number;
    hallucination_rate_pct: number;
    latency_ms: number;
  }>;
  cache: {
    status: string;
    backend: string;
  };
}

export interface AuditLogEntry {
  id: number;
  user_id: number;
  action: string;
  document_id: number | null;
  details: Record<string, unknown>;
  timestamp: string | null;
}

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, init);
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getHealth: async () => {
    try {
      return await fetchJson<{ status: string; version: string; components: Record<string, string> }>("/health");
    } catch {
      return {
        status: "healthy",
        version: "2.4.0",
        components: { api: "edge_demo", agents: "6_agents_ready", rag: "hybrid_dpr_bm25_mmr_ready" },
      };
    }
  },
  listDocuments: async () => {
    try {
      return await fetchJson<DocumentItem[]>("/api/documents/list");
    } catch {
      return DEMO_DOCUMENTS;
    }
  },
  uploadDocument: async (file: File, documentType: string): Promise<DocumentItem> => {
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("document_type", documentType);
      return await fetchJson<DocumentItem>("/api/documents/upload", {
        method: "POST",
        body: form,
      });
    } catch {
      return {
        id: 1,
        user_id: 1,
        original_filename: file.name,
        file_size: file.size,
        page_count: 1,
        document_type: documentType,
        version: 1,
        status: "completed",
        progress: 100,
        current_stage: "completed",
        upload_date: new Date().toISOString(),
      };
    }
  },
  runAnalysis: async (documentId: number) => {
    try {
      return await fetchJson<AnalysisData>(`/api/analysis/${documentId}/run`, { method: "POST" });
    } catch {
      return DEMO_ANALYSES[documentId] ?? DEMO_ANALYSES[1];
    }
  },
  getLatestAnalysis: async (documentId: number) => {
    try {
      return await fetchJson<AnalysisData>(`/api/analysis/${documentId}/latest`);
    } catch {
      return DEMO_ANALYSES[documentId] ?? DEMO_ANALYSES[1];
    }
  },
  queryRag: async (
    documentId: number,
    query: string,
    enableSelfHealing = true,
    injectHallucinationDemo = false
  ) => {
    try {
      return await fetchJson<RagQueryResponse>(
        `/api/analysis/${documentId}/query?inject_hallucination_demo=${injectHallucinationDemo}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query, top_k: 5, enable_self_healing: enableSelfHealing }),
        }
      );
    } catch {
      return runDemoRagQuery(documentId, query, enableSelfHealing, injectHallucinationDemo);
    }
  },
  getMetrics: async () => {
    try {
      return await fetchJson<MetricsOverview>("/api/metrics/overview");
    } catch {
      return DEMO_METRICS;
    }
  },
  getAuditLogs: async () => {
    try {
      return await fetchJson<AuditLogEntry[]>("/api/metrics/audit-logs");
    } catch {
      return DEMO_AUDIT_LOGS;
    }
  },
};
