"""Unit tests for Hybrid RAG, Confidence Scoring, 5-Layer Hallucination Detector & Self-Correction."""

from app.rag.answer_verifier import AnswerVerifier
from app.rag.bm25_retriever import BM25Retriever
from app.rag.confidence_scorer import ConfidenceScorer
from app.rag.document_chunker import DocumentChunker
from app.rag.embedder import DocumentEmbedder
from app.rag.hallucination_detector import HallucinationDetector
from app.rag.hybrid_retriever import HybridRetriever
from app.rag.query_reformulator import QueryReformulator
from app.rag.self_correction import SelfCorrectionPipeline
from app.rag.vector_store import DenseVectorStore


SAMPLE_TEXT = """
1. PAYMENT TERMS
Invoice is due within Net 30 days of receipt. Late payments incur 1.5% monthly interest.

2. LIABILITY CAP
Seller total liability is capped at $500,000 for direct damages.

3. FORCE MAJEURE
Neither party is liable for delays caused by unforeseen force majeure events beyond reasonable control.
"""


def test_hybrid_rag_retrieval():
    chunker = DocumentChunker(chunk_size=128, overlap=32)
    chunks = chunker.chunk_document(SAMPLE_TEXT)
    assert len(chunks) >= 1

    embedder = DocumentEmbedder()
    embs = embedder.fit_transform_chunks(chunks)

    store = DenseVectorStore()
    store.build(embs, chunks)

    bm25 = BM25Retriever()
    bm25.build_index(chunks)

    hybrid = HybridRetriever(dense_store=store, bm25_retriever=bm25)
    q_emb = embedder.embed_query("What happens if something unexpected occurs?")
    results = hybrid.retrieve("What happens if something unexpected occurs?", q_emb, k=3)
    assert len(results) >= 1
    assert "retrieval_score" in results[0]


def test_hallucination_detector_and_self_correction():
    context = [
        {
            "chunk_id": 0,
            "section": "PAYMENT TERMS",
            "content": "Invoice is due within 30 days of receipt. Late payments incur 1.5% monthly interest.",
            "retrieval_score": 0.92,
        }
    ]
    detector = HallucinationDetector()
    clean = detector.detect_hallucinations(
        answer="Invoice is due within 30 days of receipt.",
        context=context,
        query="What are payment terms?",
    )
    assert clean["is_hallucination"] is False

    hallucinated = detector.detect_hallucinations(
        answer="AcmePhantom Corp charges 250% interest effective 12/31/2099.",
        context=context,
        query="What are payment terms?",
    )
    assert hallucinated["is_hallucination"] is True
    assert hallucinated["num_issues"] >= 1

    pipeline = SelfCorrectionPipeline(
        hallucination_detector=detector,
        answer_verifier=AnswerVerifier(),
        query_reformulator=QueryReformulator(),
    )
    repaired = pipeline.correct_answer(
        answer="AcmePhantom Corp charges 250% interest effective 12/31/2099.",
        context=context,
        query="What are payment terms?",
    )
    assert repaired["corrected"] is True
    assert repaired["confidence"] >= 0.75

    scorer = ConfidenceScorer()
    score = scorer.score_answer("Invoice is due within 30 days.", context, "What are payment terms?")
    assert score["confidence"] > 0.5
    assert score["is_grounded"] is True
