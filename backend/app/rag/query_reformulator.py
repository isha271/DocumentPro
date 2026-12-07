"""Self-healing query reformulator with domain synonym expansion and optional LLM."""

from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

_LEGAL_FINANCIAL_EXPANSIONS: dict[str, list[str]] = {
    "payment": ["invoice", "net days", "billing", "fee", "compensation", "interest"],
    "pay": ["payment", "invoice", "fee", "due", "billing"],
    "liability": ["indemnification", "cap", "damages", "limitation", "consequential"],
    "terminate": ["termination", "cancel", "notice", "breach", "cure period", "survival"],
    "termination": ["notice period", "convenience", "cause", "breach", "expiration"],
    "confidential": ["nda", "proprietary", "non-disclosure", "trade secret"],
    "data": ["gdpr", "privacy", "dpa", "personal data", "security", "breach"],
    "risk": ["liability", "indemnity", "penalty", "termination", "compliance"],
    "warranty": ["representation", "sla", "uptime", "guarantee", "remedy"],
    "ip": ["intellectual property", "ownership", "license", "patent", "copyright"],
    "unexpected": ["force majeure", "act of god", "unforeseen", "disaster"],
    "equity": ["liquidation preference", "valuation", "anti-dilution", "board", "vesting"],
}


class QueryReformulator:
    """Expands or reformulates low-confidence queries for self-healing retrieval."""

    def should_reformulate(self, confidence_score: dict) -> bool:
        """Trigger reformulation when hallucination risk is high or confidence is below threshold."""
        return (
            confidence_score.get("hallucination_risk") == "high"
            or confidence_score.get("confidence", 1.0) < 0.55
        )

    def reformulate_query(
        self, original_query: str, retrieved_chunks: list[dict] | None = None
    ) -> str:
        """Generate an expanded, more specific query using domain ontology or LLM."""
        settings = get_settings()
        if settings.OPENAI_API_KEY:
            try:
                from langchain_openai import ChatOpenAI

                llm = ChatOpenAI(
                    model=settings.LLM_MODEL,
                    temperature=0,
                    api_key=settings.OPENAI_API_KEY,
                )
                context_snippet = "\n".join(
                    c.get("content", "")[:200] for c in (retrieved_chunks or [])[:3]
                )
                prompt = (
                    f"The query '{original_query}' returned low-confidence results.\n"
                    f"Document context:\n{context_snippet}\n\n"
                    "Rewrite this as a more specific legal/financial search query. "
                    "Return ONLY the new query."
                )
                resp = llm.invoke(prompt)
                rewritten = resp.content.strip().strip('"')
                if rewritten:
                    logger.info("LLM reformulated query: '%s' -> '%s'", original_query, rewritten)
                    return rewritten
            except Exception as exc:
                logger.warning("LLM reformulation failed, falling back to ontology: %s", exc)

        # Deterministic domain-ontology expansion
        lower_q = original_query.lower()
        expansions: list[str] = []
        for keyword, terms in _LEGAL_FINANCIAL_EXPANSIONS.items():
            if keyword in lower_q:
                expansions.extend(t for t in terms if t not in lower_q)

        if not expansions:
            expansions = ["clause", "terms", "obligations", "section"]

        unique_expansions = list(dict.fromkeys(expansions))[:4]
        new_query = f"{original_query} {' '.join(unique_expansions)}".strip()
        logger.info("Ontology reformulated query: '%s' -> '%s'", original_query, new_query)
        return new_query
