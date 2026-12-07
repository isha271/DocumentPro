"""Answer verifier that cross-checks each sentence against retrieved context."""

import re
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AnswerVerifier:
    """Verifies candidate answers against retrieved chunks and produces grounded corrections."""

    def verify_answer(
        self, answer: str, context: list[dict], query: str
    ) -> dict:
        """Check sentence-level support in context and build a verified answer if needed."""
        settings = get_settings()
        if not context:
            return {
                "verified": False,
                "verification_confidence": 0.0,
                "verified_claims": [],
                "unverified_claims": [answer],
                "issues": ["No retrieved context available."],
                "corrected_answer": "The uploaded document does not contain sufficient information to answer this query.",
            }

        ctx_text = " ".join(c.get("content", "") for c in context)
        ctx_tokens = set(re.findall(r"[a-z0-9]+", ctx_text.lower()))

        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", answer) if s.strip()]
        verified_claims: list[str] = []
        unverified_claims: list[str] = []

        for sent in sentences:
            sent_tokens = {
                t for t in re.findall(r"[a-z0-9]+", sent.lower()) if len(t) > 2
            }
            if not sent_tokens:
                continue
            overlap = len(sent_tokens & ctx_tokens) / len(sent_tokens)
            if overlap >= 0.45:
                verified_claims.append(sent)
            else:
                unverified_claims.append(sent)

        # If OpenAI key is configured and there are unverified claims, ask LLM to repair
        if unverified_claims and settings.OPENAI_API_KEY:
            try:
                from langchain_openai import ChatOpenAI
                import json

                llm = ChatOpenAI(
                    model=settings.LLM_MODEL,
                    temperature=0,
                    api_key=settings.OPENAI_API_KEY,
                )
                ctx_formatted = "\n\n".join(
                    f"[{c.get('section', 'Section')}] {c.get('content', '')}"
                    for c in context[:4]
                )
                prompt = (
                    f"Verify this answer strictly against the context.\n"
                    f"QUERY: {query}\nCONTEXT:\n{ctx_formatted}\nANSWER: {answer}\n\n"
                    'Return JSON: {"verified": bool, "corrected_answer": str}'
                )
                resp = llm.invoke(prompt)
                parsed = json.loads(resp.content)
                if parsed.get("corrected_answer"):
                    return {
                        "verified": bool(parsed.get("verified", False)),
                        "verification_confidence": 0.92,
                        "verified_claims": verified_claims,
                        "unverified_claims": unverified_claims,
                        "issues": [f"Unverified: {u}" for u in unverified_claims],
                        "corrected_answer": parsed["corrected_answer"],
                    }
            except Exception as exc:
                logger.debug("LLM verifier fallback: %s", exc)

        if not unverified_claims and verified_claims:
            return {
                "verified": True,
                "verification_confidence": 0.94,
                "verified_claims": verified_claims,
                "unverified_claims": [],
                "issues": [],
                "corrected_answer": answer,
            }

        # Deterministic grounded synthesis from top retrieved chunks
        top_excerpt = context[0].get("content", "").strip()
        section_name = context[0].get("section", "Document")
        grounded = (
            " ".join(verified_claims)
            if verified_claims
            else f"Based on [{section_name}]: {top_excerpt[:450]}"
        )
        return {
            "verified": False,
            "verification_confidence": round(
                len(verified_claims) / max(len(sentences), 1), 3
            ),
            "verified_claims": verified_claims,
            "unverified_claims": unverified_claims,
            "issues": [f"Claim lacks direct context support: {u}" for u in unverified_claims],
            "corrected_answer": grounded,
        }
