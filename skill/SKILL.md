---
name: documentpro-audit
description: >-
  Enterprise contract, financial disclosure, and compliance auditing skill based on
  DocumentPro's 6-agent pipeline and 5-layer hallucination self-correction framework.
  Use when auditing contracts, vendor agreements, NDAs, or financial disclosures for
  legal, financial, and regulatory risks (GDPR, SOC 2, HIPAA, SOX, ISO 27001).
---

# DocumentPro — Enterprise Contract & Disclosure Audit Skill

Run a structured, multi-stage audit over any contract, policy, or financial disclosure using DocumentPro's **6-agent workflow** and **5-layer hallucination verification** so every risk finding is grounded in exact verbatim clauses.

## Workflow (Execute in Order)

### Stage 1: Document Analysis (`DocumentAnalyzer`)
1. Identify document type (MSA, NDA, SaaS DPA, Financial Disclosure, Vendor Agreement), governing law, effective/expiration dates, and all named parties.
2. Segment the text into numbered sections/clauses so every later finding cites an exact `[Section / Clause]` reference.

### Stage 2: Risk Detection (`RiskDetector`)
Scan for high-impact commercial and legal risks, classifying each as **CRITICAL**, **HIGH**, **MEDIUM**, or **LOW**:
- **Liability & Indemnification:** Uncapped liability, asymmetric indemnification, broad consequential-damages carve-outs.
- **Termination & Lock-In:** Auto-renewal traps, excessive notice windows (>60 days), termination-for-convenience asymmetry.
- **IP & Data Rights:** Broad customer-data training/licensing rights, unclear foreground IP ownership.
- **Financial & Payment Terms:** Unilateral price-escalation clauses, hidden SLA credit exclusions, missing audit rights.

### Stage 3: Regulatory Compliance Validation (`ComplianceValidator`)
Evaluate the document against applicable frameworks using [references/compliance_rubric.md](./references/compliance_rubric.md):
- **GDPR / Data Privacy** (DPA, SCCs, breach notification SLA, subprocessor notice, deletion on termination)
- **SOC 2 / ISO 27001** (encryption at rest/in transit, access controls, annual audit attestation)
- **HIPAA** (BAA requirement, PHI safeguards, minimum-necessary rule)
- **SOX / Financial Controls** (material-change disclosure, internal-control attestation, record retention)

### Stage 4: Fact-Checking & 5-Layer Hallucination Self-Correction (`FactChecker`)
Before emitting the final report, verify **every** claim against the source text using [references/hallucination_checks.md](./references/hallucination_checks.md):
1. **Contradiction Check** — Does the finding contradict any carve-out or addendum?
2. **Missing Numeric Evidence** — Is every dollar cap, day count, or percentage quoted verbatim?
3. **Temporal Inconsistency** — Are effective dates, renewal windows, and survival periods consistent?
4. **Numerical Bounds** — Are liability caps / SLA percentages calculated accurately?
5. **Fabricated Entity Guard** — Are all party names, jurisdictions, and statutes explicitly present in the source?

If any claim fails a check, revise or remove it and re-verify before proceeding.

### Stage 5: Clause-Level Explainability (`ExplainabilityAgent`)
For each finding, attach:
- **Exact Quote:** Verbatim excerpt from the source document.
- **Risk Rationale:** Why this clause creates exposure.
- **Recommended Redline:** Concrete, balanced fallback wording.

### Stage 6: Executive Audit Report (`ReportGenerator`)
Output a clean Markdown report containing:
1. **Executive Summary & Overall Risk Score** (`0–100`, where higher = safer)
2. **Compliance Matrix** (Framework × Status: `PASS` / `PARTIAL` / `GAP` × Evidence Clause)
3. **Prioritized Findings Table** (`Severity` | `Category` | `Clause` | `Verbatim Evidence` | `Recommended Redline`)
4. **Verification Attestation** (Confirming all 5 hallucination checks passed with zero unsupported claims)
