"""Iterative self-correction pipeline for hallucination-free RAG responses."""

from app.utils.logger import get_logger

logger = get_logger(__name__)


class SelfCorrectionPipeline:
    """Iteratively detects, verifies, and repairs hallucinations (up to max_iterations)."""

    def __init__(
        self, hallucination_detector, answer_verifier, query_reformulator
    ) -> None:
        self.detector = hallucination_detector
        self.verifier = answer_verifier
        self.reformulator = query_reformulator

    def correct_answer(
        self,
        answer: str,
        context: list[dict],
        query: str,
        max_iterations: int = 3,
    ) -> dict:
        """Run up to max_iterations of detection -> verification -> repair."""
        current_answer = answer
        all_issues: list[dict] = []
        suggested_query: str | None = None

        for iteration in range(1, max_iterations + 1):
            detection = self.detector.detect_hallucinations(
                current_answer, context, query
            )
            if not detection["is_hallucination"]:
                return {
                    "answer": current_answer,
                    "corrected": iteration > 1,
                    "iterations": iteration,
                    "status": "verified" if iteration == 1 else "self_corrected",
                    "issues": all_issues,
                    "suggested_query": suggested_query,
                    "confidence": 0.95 if iteration == 1 else 0.91,
                }

            all_issues.extend(detection["detected_issues"])
            logger.warning(
                "Iteration %d detected %d hallucination(s).",
                iteration,
                len(detection["detected_issues"]),
            )

            verification = self.verifier.verify_answer(current_answer, context, query)
            if verification.get("corrected_answer") and verification["corrected_answer"] != current_answer:
                current_answer = verification["corrected_answer"]
            else:
                suggested_query = self.reformulator.reformulate_query(query, context)
                break

        return {
            "answer": current_answer,
            "corrected": True,
            "iterations": max_iterations,
            "status": "partially_corrected" if suggested_query else "max_iterations_reached",
            "issues": all_issues,
            "suggested_query": suggested_query,
            "confidence": 0.78,
        }
