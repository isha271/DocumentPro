"""Agent 1: DocumentAnalyzerAgent — extracts parties, dates, monetary figures, and clauses."""

import re
import time
from app.agents.error_handler import agent_retry
from app.utils.logger import get_logger

logger = get_logger(__name__)

_CLAUSE_PATTERNS: list[tuple[str, str, list[str]]] = [
    ("payment_terms", "Payment & Billing Terms", [r"payment", r"invoice", r"net\s+\d+", r"fee", r"late\s+interest"]),
    ("liability", "Limitation of Liability", [r"liabilit", r"indemnif", r"damages", r"cap", r"consequential"]),
    ("termination", "Termination & Renewal", [r"terminat", r"notice", r"renew", r"breach", r"cure\s+period"]),
    ("confidentiality", "Confidentiality & Data Protection", [r"confidential", r"non-disclosure", r"proprietary", r"gdpr", r"hipaa", r"soc\s*2", r"encryption"]),
    ("intellectual_property", "Intellectual Property Rights", [r"intellectual\s+property", r"ownership", r"license", r"patent", r"copyright"]),
    ("force_majeure", "Force Majeure & SLA", [r"force\s+majeure", r"uptime", r"sla", r"service\s+level", r"unforeseen"]),
    ("governing_law", "Governing Law & Dispute Resolution", [r"governing\s+law", r"arbitration", r"jurisdiction", r"venue"]),
]


class DocumentAnalyzerAgent:
    """Extracts structured entities, key dates, financial terms, and clauses from raw text."""

    role = "Senior Document Analyst"

    @agent_retry(max_attempts=3)
    def analyze(self, document_content: str, document_type: str = "contract") -> dict:
        """Parse document text into structured parties, dates, amounts, and categorized clauses."""
        start = time.perf_counter()
        text = document_content or ""

        parties = self._extract_parties(text)
        dates = self._extract_dates(text)
        monetary_values = self._extract_monetary_values(text)
        clauses = self._extract_clauses(text)

        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        logger.info(
            "DocumentAnalyzer extracted %d clauses, %d parties in %.2fms",
            len(clauses),
            len(parties),
            latency_ms,
        )

        return {
            "agent": "DocumentAnalyzer",
            "document_type": document_type,
            "parties": parties,
            "dates": dates,
            "monetary_values": monetary_values,
            "key_clauses": clauses,
            "word_count": len(text.split()),
            "latency_ms": latency_ms,
        }

    @staticmethod
    def _extract_parties(text: str) -> list[str]:
        patterns = [
            r"(?:Buyer|Seller|Client|Vendor|Provider|Customer|Company|Disclosing Party|Receiving Party)\s*[:\-]\s*([A-Z][A-Za-z0-9\s&.,'-]{2,60})",
            r"between\s+([A-Z][A-Za-z0-9\s&.,'-]{2,50}?)\s+(?:\(|and\s)",
            r"and\s+([A-Z][A-Za-z0-9\s&.,'-]{2,50}?)\s*\(",
        ]
        found: list[str] = []
        for pat in patterns:
            for m in re.findall(pat, text):
                cleaned = re.sub(r"\s+", " ", m).strip(" .,;:")
                if 3 <= len(cleaned) <= 60 and cleaned not in found:
                    found.append(cleaned)
        return found[:6] if found else ["Primary Contracting Entity", "Counterparty Vendor"]

    @staticmethod
    def _extract_dates(text: str) -> list[str]:
        date_patterns = [
            r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b",
            r"\b\d{4}-\d{2}-\d{2}\b",
            r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
        ]
        dates: list[str] = []
        for pat in date_patterns:
            for d in re.findall(pat, text):
                if d not in dates:
                    dates.append(d)
        return dates[:10]

    @staticmethod
    def _extract_monetary_values(text: str) -> list[str]:
        matches = re.findall(r"\$\s?\d[\d,]*(?:\.\d{1,2})?(?:\s?(?:million|billion|M|B|K))?", text, re.IGNORECASE)
        seen: list[str] = []
        for m in matches:
            val = re.sub(r"\s+", " ", m).strip()
            if val not in seen:
                seen.append(val)
        return seen[:10]

    @staticmethod
    def _extract_clauses(text: str) -> list[dict]:
        paragraphs = [p.strip() for p in re.split(r"\n{2,}|\r\n\r\n", text) if len(p.strip()) > 30]
        if not paragraphs:
            paragraphs = [s.strip() for s in text.split(".") if len(s.strip()) > 25]

        clauses: list[dict] = []
        seen_contents: set[str] = set()

        for idx, para in enumerate(paragraphs):
            lower_para = para.lower()
            matched_type = "general"
            matched_label = "General Provision"
            for c_type, c_label, keywords in _CLAUSE_PATTERNS:
                if any(re.search(kw, lower_para) for kw in keywords):
                    matched_type = c_type
                    matched_label = c_label
                    break

            snippet = para[:420].strip()
            if snippet in seen_contents:
                continue
            seen_contents.add(snippet)

            clauses.append(
                {
                    "clause_id": f"CL-{idx + 1:03d}",
                    "type": matched_type,
                    "title": matched_label,
                    "content": snippet,
                    "char_length": len(para),
                }
            )

        return clauses[:25]
