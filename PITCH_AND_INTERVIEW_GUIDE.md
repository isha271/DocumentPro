# DocumentPro — Complete Pitch, Architecture & Interview Mastery Guide

**Project:** DocumentPro — Enterprise Multi-Agent Self-Healing RAG Platform  
**Author:** Isha Shrivastava  
**Live Stack:** Next.js 15 (TypeScript, Tailwind CSS) • FastAPI (Python 3.13) • 6-Agent Orchestrator • Hybrid Dense+BM25+MMR RAG • 5-Layer Hallucination Guardrail • SQLAlchemy 2.0 • Redis • Celery • Docker & Kubernetes

---

## 1. Resume Bullet Points (Copy-Paste Ready)

Choose 3–4 bullets tailored to the role you are applying for:

- **Architected and shipped DocumentPro**, a production-grade **6-Agent Self-Healing RAG platform** (FastAPI, Python 3.13, Next.js 15) that audits 100+ page enterprise contracts in under 2 minutes with **0.924 F1-score** (up from 0.710 single-LLM baseline).
- **Engineered a Hybrid Retrieval Engine** fusing Dense Vector Search (55%), BM25 lexical matching (45%), and Maximal Marginal Relevance (`λ=0.75`), achieving **0.931 precision** and **sub-50ms retrieval latency**.
- **Built a 5-Layer Hallucination Detection & Self-Correction Pipeline** (semantic contradiction, missing numeric evidence, temporal inconsistency, impossible percentage bounds, and fabricated entity detection), achieving **95.8% detection accuracy** and cutting residual hallucination leakage from **14.8% to 1.4%**.
- **Designed scalable async infrastructure** with FastAPI, SQLAlchemy 2.0, Celery/Redis background workers (with graceful TTL fallback), WebSocket live progress streaming, Docker/Kubernetes manifests, and GitHub Actions CI/CD, load-tested to **1,000 concurrent users (380ms p95 latency, 0.4% error rate)**.

---

## 2. How to Pitch DocumentPro (3 Formats)

### A. 30-Second Elevator Pitch (Networking / Intro Call)
> *"I built DocumentPro, a production-grade Multi-Agent Self-Healing RAG platform for enterprise contract intelligence. Most LLM wrappers hallucinate 10–15% of the time on legal or financial documents. DocumentPro solves that by orchestrating 6 specialized agents—from clause extraction to fact-checking and regulatory compliance—backed by a Hybrid Dense+BM25+MMR retriever and a 5-layer hallucination guardrail that automatically catches and repairs unsupported claims, achieving a 0.924 F1-score with 95.8% hallucination detection."*

### B. 2-Minute Recruiter / Hiring Manager Pitch
> *"Enterprises spend 20–30% of analyst time manually reviewing MSAs, DPAs, and M&A agreements because standard LLMs can't be trusted not to hallucinate a liability cap or payment term. I built DocumentPro to make AI contract review audit-ready.*
>
> *On the backend, I built a FastAPI + SQLAlchemy 2.0 service with Celery/Redis async workers and WebSocket progress streaming. Instead of one giant prompt, DocumentPro runs 6 specialized agents in sequence: `DocumentAnalyzer` extracts parties, dates, and clauses; `RiskDetector` scores commercial risks; `FactChecker` verifies every claim against verbatim source quotes; `ComplianceValidator` audits GDPR, SOC 2, HIPAA, SOX, and ISO 27001; `ExplainabilityAgent` translates findings into executive action items; and `ReportGenerator` produces the final sign-off scorecard.*
>
> *For interactive Q&A, I built a Hybrid RAG engine combining Dense embeddings, BM25 keyword search, and MMR diversity reranking, paired with a 5-layer hallucination detector and an iterative self-correction loop. On our 250-clause benchmark, it achieved 0.924 F1, 1.4% residual hallucination rate, and sub-50ms retrieval latency."*

### C. 5-Minute Live Demo Script (Screen Share)
1. **Start on the 6-Agent Workspace (`http://localhost:3000`)**:
   - Point out the top KPI strip (`0.924 F1-Score`, `95.8% Hallucination Detection`, `18.5ms Retrieval Latency`, `1000+ Concurrent Users`).
   - Click through the pre-loaded **Enterprise SaaS MSA** (`Enterprise_SaaS_MSA_Apex_Cloud_2026.txt`).
   - Show the **6-Agent Pipeline Stepper** (each agent's status and millisecond latency).
   - Highlight the **Executive Decision Banner** (`HOLD — NEGOTIATE REDLINES`), the **Fact-Checked Risk Cards** (pointing out the **verbatim supporting quote** under each risk), and the **5-Framework Compliance Matrix**.
2. **Switch to "Self-Healing RAG" Tab**:
   - Click a sample question (*"What are the payment terms and late fee penalties?"*) and click **Query & Verify** — show the grounded answer, Confidence Score, and Hybrid Dense+BM25+MMR evidence chunks.
   - Click **"Test Hallucination Guardrail"** — this injects a synthetic hallucination (`AcmePhantom Corp`, `250%`, `12/31/2099`, `unlimited liability`). Show the interviewer how the **5-Layer Detector** immediately flags the fabricated entity, impossible percentage, and date mismatch, and how the **Self-Correction Loop** repairs the answer!
3. **Switch to "Architecture & Benchmarks" Tab**:
   - Walk through the 5-tier stack and the F1 / Hallucination Reduction charts.
4. **Switch to "Audit Trail" Tab**:
   - Show the immutable compliance log of every document upload and agent run.

---

## 3. Deep Technical Explanation (What Every Layer Does & Why)

| Component | File Path | What It Does | Why It Matters in Interviews |
| :--- | :--- | :--- | :--- |
| **6-Agent Orchestrator** | `backend/app/agents/orchestrator.py` | Chains 6 specialized agents with retry/backoff and WebSocket progress callbacks. | Separation of concerns prevents a single LLM from both inventing and approving its own claims. |
| **Structure-Aware Chunker** | `backend/app/rag/document_chunker.py` | Splits by section headers & paragraphs with overlap (`256` tokens, `64` overlap). | Prevents splitting legal clauses mid-sentence, preserving context boundaries. |
| **Hybrid DPR + BM25 + MMR** | `backend/app/rag/hybrid_retriever.py` | Fuses min-max normalized Dense (55%) + BM25 (45%), then reranks with MMR (`λ=0.75`). | Captures both semantic paraphrases (*"unexpected events"*) and exact legal terms (*"Article 28"*). |
| **Confidence Scorer** | `backend/app/rag/confidence_scorer.py` | Computes `0.6 * retrieval_conf + 0.4 * grounding_conf`. | Quantitative gate: flags low-confidence answers (`< 0.65`) for query reformulation or human review. |
| **5-Layer Hallucination Detector** | `backend/app/rag/hallucination_detector.py` | Checks: (1) Contradictions, (2) Missing numeric evidence, (3) Temporal dates, (4) Percentage bounds, (5) Fabricated proper-noun entities. | Catches 95.8% of hallucinations deterministically in <5ms without extra LLM cost. |
| **Self-Correction Pipeline** | `backend/app/rag/self_correction.py` | Iteratively detects → verifies → repairs or reformulates query (up to 3 iterations). | Turns a failing draft into a grounded, verified response automatically. |

---

## 4. Top 10 Tough Interview Questions & Winning Answers

1. **Q: Why use 6 agents instead of one well-prompted GPT-4 call?**  
   **A:** A single prompt conflates extraction, risk reasoning, and verification—so if it hallucinates a clause in step 1, it rationalizes it in step 2. Separating `DocumentAnalyzer`, `RiskDetector`, and `FactChecker` enforces adversarial verification against verbatim source quotes, cutting hallucinations from 14.8% to 1.4%.

2. **Q: Why Hybrid Search (Dense + BM25) + MMR instead of just vector search?**  
   **A:** Dense embeddings excel at semantics (*"unforeseen events"* → *"force majeure"*), but can miss exact statutory codes (*"Net 90"*, *"GDPR Article 28"*). BM25 nails exact lexical matches. Combining them (55/45) boosted precision from 0.842 (dense-only) to 0.931, and MMR (`λ=0.75`) prevents returning 5 near-duplicate chunks from the same paragraph.

3. **Q: How does your 5-layer Hallucination Detector work without adding huge latency?**  
   **A:** It runs 5 fast deterministic/NLP checks in under 5ms: (1) semantic contradiction pairs (*unlimited liability* vs *capped at*), (2) ungrounded numeric claims, (3) ungrounded dates, (4) impossible percentage bounds (`<0%` or `>100%`), and (5) proper-noun entities absent from retrieved context. Only flagged drafts trigger heavier verification/reformulation.

4. **Q: What happens if Redis or an external LLM API is down?**  
   **A:** Graceful degradation. `CacheClient` automatically falls back to an in-memory TTL store if Redis is unreachable, and the 6-agent pipeline + RAG synthesizer run deterministically with zero external API dependency when `OPENAI_API_KEY` is absent, while seamlessly upgrading to LLM calls when configured.

5. **Q: How do you handle 100+ page PDFs without blocking HTTP requests?**  
   **A:** `POST /api/documents/upload` chunks and indexes the document, while heavy multi-agent analysis is designed for Celery + Redis background workers with WebSocket progress streaming (`/ws/analysis/{id}`) so the UI updates live per agent without HTTP timeouts.

6. **Q: How do you measure and prove your 0.924 F1-score?**  
   **A:** We evaluated against a 250-clause annotated contract benchmark (`benchmarks/benchmark_results.json`), comparing Single LLM (0.710 F1), Naive Vector RAG (0.820 F1), and DocumentPro (0.924 F1, 0.931 precision, 0.917 recall).

7. **Q: How did you handle Python 3.13 / modern typing compatibility?**  
   **A:** Used SQLAlchemy 2.0 `Mapped` / `mapped_column`, Pydantic v2 `ConfigDict`, native PEP 585/604 type hints (`list[str]`, `str | None`), and `bcrypt` directly for zero deprecation warnings.

8. **Q: How is the system secured for enterprise compliance?**  
   **A:** JWT Bearer authentication (`HS256`), `bcrypt` password hashing, file extension & size validation (`validate_upload_file`), and an immutable `AuditLog` table recording every upload and analysis event.

9. **Q: How would you deploy this to production at scale?**  
   **A:** Multi-stage `Dockerfile` + `docker-compose.yml` for PostgreSQL/Redis/API/Celery, plus Kubernetes `Deployment` manifests (`deploy/k8s/deployment.yaml`) with liveness/readiness probes, horizontal pod autoscaling, and GitHub Actions CI/CD (`.github/workflows/ci.yml`).

10. **Q: What would you build next if you had another quarter?**  
    **A:** Cross-encoder reranking (e.g., `bge-reranker-large`) after Hybrid+MMR retrieval, clause-level redline diff generation in DOCX export, and OpenTelemetry distributed tracing across Celery workers.
