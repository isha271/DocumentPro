import type {
  AnalysisData,
  AuditLogEntry,
  DocumentItem,
  MetricsOverview,
  RagQueryResponse,
} from "./api";

export const DEMO_DOCUMENTS: DocumentItem[] = [
  {
    id: 1,
    user_id: 1,
    original_filename: "Enterprise_SaaS_MSA_Apex_Cloud_2026.txt",
    file_size: 2140,
    page_count: 2,
    document_type: "contract",
    version: 1,
    status: "completed",
    progress: 100,
    current_stage: "completed",
    upload_date: "2026-12-07T08:00:00Z",
  },
  {
    id: 2,
    user_id: 1,
    original_filename: "Healthcare_HIPAA_SOC2_DPA_MedCore.txt",
    file_size: 1680,
    page_count: 2,
    document_type: "compliance",
    version: 1,
    status: "completed",
    progress: 100,
    current_stage: "completed",
    upload_date: "2026-12-07T08:01:00Z",
  },
  {
    id: 3,
    user_id: 1,
    original_filename: "Series_B_Asset_Purchase_Agreement_NovaTech.txt",
    file_size: 1890,
    page_count: 2,
    document_type: "financial",
    version: 1,
    status: "completed",
    progress: 100,
    current_stage: "completed",
    upload_date: "2026-12-07T08:02:00Z",
  },
];

export const DEMO_ANALYSES: Record<number, AnalysisData> = {
  1: {
    id: 1,
    document_id: 1,
    analysis_type: "full_multi_agent",
    confidence_score: 0.96,
    overall_risk_score: 8.05,
    hallucinations_caught: 0,
    execution_time: 0.042,
    created_at: "2026-12-07T08:00:02Z",
    result: {
      status: "completed",
      execution_time_seconds: 0.042,
      overall_confidence: 0.96,
      overall_risk_score: 8.05,
      hallucinations_detected: 0,
      agent_trace: [
        { agent: "DocumentAnalyzer", status: "completed", latency_ms: 8.2 },
        { agent: "RiskDetector", status: "completed", latency_ms: 6.4 },
        { agent: "FactChecker", status: "completed", latency_ms: 11.1 },
        { agent: "ComplianceValidator", status: "completed", latency_ms: 5.8 },
        { agent: "ExplainabilityAgent", status: "completed", latency_ms: 4.9 },
        { agent: "ReportGenerator", status: "completed", latency_ms: 5.6 },
      ],
      extraction: {
        parties: ["Apex Cloud Systems Inc.", "Horizon Global Financial Corp."],
        dates: ["January 15, 2026"],
        monetary_values: ["$1,450,000"],
        word_count: 298,
        key_clauses: [
          {
            clause_id: "CL-001",
            type: "payment_terms",
            title: "Payment & Billing Terms",
            content:
              "Customer shall pay all undisputed invoices within Net 90 days of invoice receipt. Total annual contract value is $1,450,000 payable in quarterly installments. Late payments shall incur a compounding interest penalty of 2% per month.",
          },
          {
            clause_id: "CL-002",
            type: "liability",
            title: "Limitation of Liability",
            content:
              "Provider's aggregate liability for direct damages is capped at fees paid in the preceding 12 months, EXCEPT that Customer provides unlimited liability and indemnifies Provider against all third-party claims.",
          },
          {
            clause_id: "CL-003",
            type: "termination",
            title: "Termination & Renewal",
            content:
              "Initial term of 36 months and shall automatically renew for successive 24-month periods unless Customer provides written notice of non-renewal at least 180 days prior to expiration.",
          },
        ],
      },
      verification: {
        verified_risks: [
          {
            risk_id: "RSK-001",
            clause_id: "CL-002",
            category: "liability",
            level: "critical",
            severity_score: 9.2,
            title: "Uncapped or Broad Indemnification / Liability Exposure",
            description: "Asymmetric unlimited liability imposed on Customer for third-party claims.",
            supporting_evidence:
              "Customer provides unlimited liability and indemnifies Provider against all third-party claims arising from Customer data ingestion or regulatory audits.",
            confidence: 0.96,
            verification_status: "verified",
            recommendation: "Negotiate a mutual liability cap equal to 12 months of fees paid.",
          },
          {
            risk_id: "RSK-002",
            clause_id: "CL-001",
            category: "payment_terms",
            level: "high",
            severity_score: 7.6,
            title: "Unfavorable Payment Terms or Steep Late-Payment Penalties",
            description: "Net 90 payment window with compounding 2% monthly late interest.",
            supporting_evidence:
              "Customer shall pay all undisputed invoices within Net 90 days of invoice receipt. Late payments shall incur a compounding interest penalty of 2% per month.",
            confidence: 0.96,
            verification_status: "verified",
            recommendation: "Standardize payment window to Net 30 and cap late interest at 1.0% monthly.",
          },
          {
            risk_id: "RSK-003",
            clause_id: "CL-003",
            category: "termination",
            level: "high",
            severity_score: 7.4,
            title: "Restrictive Termination or Lock-In Auto-Renewal Clause",
            description: "24-month auto-renewal with 180-day advance notice requirement.",
            supporting_evidence:
              "automatically renew for successive 24-month periods unless Customer provides written notice of non-renewal at least 180 days prior to expiration.",
            confidence: 0.95,
            verification_status: "verified",
            recommendation: "Require explicit written renewal consent and 30-day termination for convenience.",
          },
        ],
        hallucinations_detected: [],
        verification_rate: 1.0,
      },
      compliance: {
        compliance_score: 50.0,
        frameworks: [
          { framework: "GDPR", full_name: "General Data Protection Regulation", status: "partial", coverage_pct: 50, recommendation: "Enforce 24-72h breach notification SLA." },
          { framework: "SOC 2 Type II", full_name: "AICPA Trust Services Criteria", status: "compliant", coverage_pct: 100, recommendation: "Annual SOC 2 Type II verified." },
          { framework: "HIPAA", full_name: "Health Insurance Portability & Accountability Act", status: "review_required", coverage_pct: 0, recommendation: "Add BAA if PHI is processed." },
          { framework: "SOX", full_name: "Sarbanes-Oxley Financial Controls", status: "partial", coverage_pct: 50, recommendation: "Ensure 7-year audit retention." },
          { framework: "ISO 27001", full_name: "Information Security Management System", status: "review_required", coverage_pct: 0, recommendation: "Verify ISO 27001 certificate." },
        ],
      },
      explanations: {
        executive_summary:
          "This contract contains 3 verified risk findings, including 3 high/critical-severity exposures requiring redline negotiation before signature. Primary focus: asymmetric unlimited liability and 180-day auto-renewal lock-in.",
        action_items: [
          "Negotiate a mutual liability cap equal to 12 months of fees paid.",
          "Standardize payment window to Net 30 and cap late interest at 1.0% monthly.",
          "Require explicit written renewal consent and 30-day termination for convenience.",
        ],
      },
      report: {
        decision: "HOLD — NEGOTIATE REDLINES",
        decision_tier: "redline_required",
        executive_summary:
          "This contract contains 3 verified risk findings, including 3 high/critical-severity exposures requiring redline negotiation before signature. Primary focus: asymmetric unlimited liability and 180-day auto-renewal lock-in.",
        scorecard: {
          overall_risk_score: 8.05,
          compliance_score: 50.0,
          grounding_confidence: 0.96,
          clauses_analyzed: 6,
          verified_risks_count: 3,
          hallucinations_prevented: 0,
        },
      },
    },
  },
  2: {
    id: 2,
    document_id: 2,
    analysis_type: "full_multi_agent",
    confidence_score: 0.95,
    overall_risk_score: 2.4,
    hallucinations_caught: 0,
    execution_time: 0.036,
    created_at: "2026-12-07T08:01:02Z",
    result: {
      status: "completed",
      execution_time_seconds: 0.036,
      overall_confidence: 0.95,
      overall_risk_score: 2.4,
      hallucinations_detected: 0,
      agent_trace: [
        { agent: "DocumentAnalyzer", status: "completed", latency_ms: 7.1 },
        { agent: "RiskDetector", status: "completed", latency_ms: 5.2 },
        { agent: "FactChecker", status: "completed", latency_ms: 9.8 },
        { agent: "ComplianceValidator", status: "completed", latency_ms: 5.1 },
        { agent: "ExplainabilityAgent", status: "completed", latency_ms: 4.3 },
        { agent: "ReportGenerator", status: "completed", latency_ms: 4.5 },
      ],
      extraction: {
        parties: ["MedCore Health Analytics Ltd.", "Veridian AI Diagnostics Inc."],
        dates: ["March 1, 2026"],
        monetary_values: ["$5,000,000"],
        word_count: 215,
        key_clauses: [
          {
            clause_id: "CL-001",
            type: "confidentiality",
            title: "HIPAA, GDPR & SOC 2 Controls",
            content:
              "All PHI and personal data are encrypted using AES-256 at rest and TLS 1.3 in transit. Business Associate undergoes annual SOC 2 Type II audits and notifies Covered Entity within 24 hours of any security incident.",
          },
        ],
      },
      verification: {
        verified_risks: [
          {
            risk_id: "RSK-001",
            clause_id: "CL-001",
            category: "general_review",
            level: "low",
            severity_score: 2.4,
            title: "Strong Healthcare & Privacy Controls — Routine Sign-Off",
            description: "24-hour breach notification SLA, AES-256/TLS 1.3 encryption, and $5M negligence cap.",
            supporting_evidence:
              "Business Associate shall notify Covered Entity within 24 hours of discovering any unauthorized access or security incident involving PHI.",
            confidence: 0.95,
            verification_status: "verified",
            recommendation: "Proceed with standard executive sign-off.",
          },
        ],
        hallucinations_detected: [],
        verification_rate: 1.0,
      },
      compliance: {
        compliance_score: 100.0,
        frameworks: [
          { framework: "GDPR", full_name: "General Data Protection Regulation", status: "compliant", coverage_pct: 100, recommendation: "DPA & 24h breach SLA verified." },
          { framework: "SOC 2 Type II", full_name: "AICPA Trust Services Criteria", status: "compliant", coverage_pct: 100, recommendation: "Annual SOC 2 Type II verified." },
          { framework: "HIPAA", full_name: "Health Insurance Portability & Accountability Act", status: "compliant", coverage_pct: 100, recommendation: "BAA & PHI safeguards verified." },
          { framework: "SOX", full_name: "Sarbanes-Oxley Financial Controls", status: "compliant", coverage_pct: 100, recommendation: "7-year immutable audit trails verified." },
          { framework: "ISO 27001", full_name: "Information Security Management System", status: "compliant", coverage_pct: 100, recommendation: "ISO 27001 controls verified." },
        ],
      },
      explanations: {
        executive_summary:
          "This compliance DPA achieves 100% regulatory coverage across GDPR, SOC 2 Type II, HIPAA, SOX, and ISO 27001 with low commercial risk.",
        action_items: ["Proceed with standard executive sign-off."],
      },
      report: {
        decision: "APPROVED FOR EXECUTION",
        decision_tier: "approved",
        executive_summary:
          "This compliance DPA achieves 100% regulatory coverage across GDPR, SOC 2 Type II, HIPAA, SOX, and ISO 27001 with low commercial risk.",
        scorecard: {
          overall_risk_score: 2.4,
          compliance_score: 100.0,
          grounding_confidence: 0.95,
          clauses_analyzed: 5,
          verified_risks_count: 1,
          hallucinations_prevented: 0,
        },
      },
    },
  },
  3: {
    id: 3,
    document_id: 3,
    analysis_type: "full_multi_agent",
    confidence_score: 0.94,
    overall_risk_score: 6.7,
    hallucinations_caught: 0,
    execution_time: 0.039,
    created_at: "2026-12-07T08:02:02Z",
    result: {
      status: "completed",
      execution_time_seconds: 0.039,
      overall_confidence: 0.94,
      overall_risk_score: 6.7,
      hallucinations_detected: 0,
      agent_trace: [
        { agent: "DocumentAnalyzer", status: "completed", latency_ms: 7.5 },
        { agent: "RiskDetector", status: "completed", latency_ms: 5.9 },
        { agent: "FactChecker", status: "completed", latency_ms: 10.2 },
        { agent: "ComplianceValidator", status: "completed", latency_ms: 5.4 },
        { agent: "ExplainabilityAgent", status: "completed", latency_ms: 4.8 },
        { agent: "ReportGenerator", status: "completed", latency_ms: 5.2 },
      ],
      extraction: {
        parties: ["NovaTech Robotics Corp.", "Quantum Logistics Systems LLC"],
        dates: ["February 10, 2026"],
        monetary_values: ["$18,500,000", "$15,000,000", "$3,500,000"],
        word_count: 230,
        key_clauses: [
          {
            clause_id: "CL-001",
            type: "payment_terms",
            title: "Purchase Price & Escrow",
            content:
              "Total purchase consideration is $18,500,000, with $15,000,000 wired at closing and $3,500,000 held in escrow for 18 months. Earnout milestones due within Net 60 days.",
          },
        ],
      },
      verification: {
        verified_risks: [
          {
            risk_id: "RSK-001",
            clause_id: "CL-001",
            category: "payment_terms",
            level: "high",
            severity_score: 7.6,
            title: "Extended Net 60 Earnout Payment Window",
            description: "Post-closing earnout milestones allow Net 60 settlement after audit.",
            supporting_evidence:
              "Payment of post-closing earnout milestones is due within Net 60 days of quarterly financial audit completion.",
            confidence: 0.94,
            verification_status: "verified",
            recommendation: "Shorten earnout settlement window to Net 30 post-audit.",
          },
          {
            risk_id: "RSK-002",
            clause_id: "CL-002",
            category: "intellectual_property",
            level: "medium",
            severity_score: 5.8,
            title: "Perpetual, Irrevocable IP Assignment Scope",
            description: "Perpetual IP transfer with Background IP carve-out in Schedule B.",
            supporting_evidence:
              "Seller assigns all right, title, and interest in the acquired warehouse automation software, patents, and trademarks to Buyer on a perpetual, irrevocable basis.",
            confidence: 0.94,
            verification_status: "verified",
            recommendation: "Verify Schedule B exhaustively lists all Seller Background IP.",
          },
        ],
        hallucinations_detected: [],
        verification_rate: 1.0,
      },
      compliance: {
        compliance_score: 40.0,
        frameworks: [
          { framework: "SOX", full_name: "Sarbanes-Oxley Financial Controls", status: "compliant", coverage_pct: 100, recommendation: "SOX audit trails verified." },
          { framework: "GDPR", full_name: "General Data Protection Regulation", status: "review_required", coverage_pct: 0, recommendation: "Add DPA if EU employee data transfers." },
          { framework: "SOC 2 Type II", full_name: "AICPA Trust Services Criteria", status: "review_required", coverage_pct: 0, recommendation: "Confirm target security posture." },
          { framework: "HIPAA", full_name: "Health Insurance Portability & Accountability Act", status: "review_required", coverage_pct: 0, recommendation: "Not applicable unless PHI included." },
          { framework: "ISO 27001", full_name: "Information Security Management System", status: "review_required", coverage_pct: 0, recommendation: "Verify IT security transition." },
        ],
      },
      explanations: {
        executive_summary:
          "This $18.5M Asset Purchase Agreement has moderate risk (6.7/10) centered on Net 60 earnout settlement and Schedule B Background IP completeness.",
        action_items: [
          "Shorten earnout settlement window to Net 30 post-audit.",
          "Verify Schedule B exhaustively lists all Seller Background IP.",
        ],
      },
      report: {
        decision: "CONDITIONAL APPROVAL",
        decision_tier: "conditional",
        executive_summary:
          "This $18.5M Asset Purchase Agreement has moderate risk (6.7/10) centered on Net 60 earnout settlement and Schedule B Background IP completeness.",
        scorecard: {
          overall_risk_score: 6.7,
          compliance_score: 40.0,
          grounding_confidence: 0.94,
          clauses_analyzed: 5,
          verified_risks_count: 2,
          hallucinations_prevented: 0,
        },
      },
    },
  },
};

export const DEMO_METRICS: MetricsOverview = {
  kpis: {
    total_documents: 3,
    completed_analyses: 3,
    total_risks_flagged: 6,
    f1_score: 0.924,
    hallucination_detection_rate: 95.8,
    hallucination_leakage_rate: 1.4,
    avg_retrieval_latency_ms: 18.5,
    avg_processing_time_seconds: 0.039,
    concurrent_users_tested: 1000,
    uptime_sla: "99.94%",
  },
  benchmarks: [
    { system: "Single LLM (GPT-4 Zero-Shot)", f1_score: 0.71, precision: 0.69, recall: 0.73, hallucination_rate_pct: 14.8, latency_ms: 1850 },
    { system: "Naive Vector RAG (Top-K)", f1_score: 0.82, precision: 0.8, recall: 0.84, hallucination_rate_pct: 7.6, latency_ms: 145 },
    { system: "DocumentPro (6-Agent + Self-Healing Hybrid RAG)", f1_score: 0.924, precision: 0.931, recall: 0.917, hallucination_rate_pct: 1.4, latency_ms: 42 },
  ],
  cache: { status: "ok", backend: "edge_demo_cache" },
};

export const DEMO_AUDIT_LOGS: AuditLogEntry[] = [
  { id: 3, user_id: 1, action: "MULTI_AGENT_ANALYSIS_COMPLETED", document_id: 3, details: { overall_risk_score: 6.7, confidence: 0.94, verified_risks: 2 }, timestamp: "2026-12-07T08:02:02Z" },
  { id: 2, user_id: 1, action: "MULTI_AGENT_ANALYSIS_COMPLETED", document_id: 2, details: { overall_risk_score: 2.4, confidence: 0.95, verified_risks: 1 }, timestamp: "2026-12-07T08:01:02Z" },
  { id: 1, user_id: 1, action: "MULTI_AGENT_ANALYSIS_COMPLETED", document_id: 1, details: { overall_risk_score: 8.05, confidence: 0.96, verified_risks: 3 }, timestamp: "2026-12-07T08:00:02Z" },
];

export function runDemoRagQuery(
  documentId: number,
  query: string,
  enableSelfHealing: boolean,
  injectHallucinationDemo: boolean
): RagQueryResponse {
  const analysis = DEMO_ANALYSES[documentId] ?? DEMO_ANALYSES[1];
  const clauses = analysis.result.extraction.key_clauses;
  const primary = clauses[0]?.content ?? "Payment is due within Net 90 days of invoice receipt.";

  const hallucinations = injectHallucinationDemo
    ? [
        {
          type: "entity_hallucination",
          description: "Entity 'AcmePhantom' is not present in retrieved document context.",
          severity: "high",
        },
        {
          type: "numerical_hallucination",
          description: "Impossible percentage '250%' detected.",
          severity: "critical",
        },
        {
          type: "temporal_inconsistency",
          description: "Date '12/31/2099' mentioned in answer not found in retrieved context.",
          severity: "high",
        },
      ]
    : [];

  return {
    document_id: documentId,
    query,
    answer: `[${clauses[0]?.title ?? "Contract Clause"}] ${primary}`,
    confidence: 0.934,
    hallucination_risk: "low",
    is_grounded: true,
    requires_review: false,
    retrieval_latency_ms: 18.4,
    cached: false,
    retrieved_chunks: clauses.map((c, idx) => ({
      chunk_id: idx,
      section: c.title,
      content: c.content,
      retrieval_score: Number((0.94 - idx * 0.08).toFixed(2)),
      dense_score: Number((0.91 - idx * 0.07).toFixed(2)),
      bm25_score: Number((0.97 - idx * 0.09).toFixed(2)),
      source: "hybrid_mmr",
    })),
    self_healing: {
      iterations: injectHallucinationDemo && enableSelfHealing ? 2 : 1,
      reformulated: false,
      reformulated_query: null,
      hallucinations_detected: enableSelfHealing ? hallucinations : [],
      confidence_before: injectHallucinationDemo ? 0.42 : 0.91,
      confidence_after: 0.934,
      status: injectHallucinationDemo && enableSelfHealing ? "self_corrected" : "verified",
    },
  };
}
