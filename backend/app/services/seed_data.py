"""Enterprise sample contract corpus seeded on initial startup for immediate evaluation."""

from sqlalchemy.orm import Session
from app.api.auth import get_or_create_demo_user
from app.database.models import Document
from app.services.analysis_service import AnalysisService
from app.services.document_service import DocumentService
from app.utils.logger import get_logger

logger = get_logger(__name__)

_SAMPLE_DOCUMENTS: list[dict] = [
    {
        "filename": "Enterprise_SaaS_MSA_Apex_Cloud_2026.txt",
        "document_type": "contract",
        "content": """ENTERPRISE MASTER SERVICES AGREEMENT

This Master Services Agreement (the "Agreement") is entered into effective January 15, 2026, between Apex Cloud Systems Inc. ("Provider") and Horizon Global Financial Corp. ("Customer").

1. PAYMENT TERMS AND FEES
Customer shall pay all undisputed invoices within Net 90 days of invoice receipt. Total annual contract value is $1,450,000 payable in quarterly installments. Late payments shall incur a compounding interest penalty of 2% per month until paid in full. All fees are non-refundable once invoiced.

2. LIMITATION OF LIABILITY AND INDEMNIFICATION
Provider's aggregate liability for direct damages is capped at fees paid in the preceding 12 months, EXCEPT that Customer provides unlimited liability and indemnifies Provider against all third-party claims arising from Customer data ingestion or regulatory audits.

3. TERM AND AUTOMATIC RENEWAL
This Agreement has an initial term of 36 months and shall automatically renew for successive 24-month periods unless Customer provides written notice of non-renewal at least 180 days prior to expiration. Early termination incurs an early termination fee equal to 100% of remaining contract value.

4. DATA PRIVACY, SOC 2, AND BREACH NOTIFICATION
Provider maintains SOC 2 Type II certification and encrypts Customer data at rest using AES-256 and in transit via TLS 1.3. In the event of a security incident, Provider shall notify Customer within 30 days of confirmation. Provider may engage third-party subprocessors and perform cross-border transfers without prior written consent.

5. SERVICE LEVEL AGREEMENT (SLA)
Provider targets 99.5% monthly uptime. Customer's sole remedy for downtime is a 5% service credit applied to the next invoice.

6. GOVERNING LAW AND DISPUTE RESOLUTION
This Agreement is governed by the laws of the State of Delaware. All disputes shall be resolved via binding arbitration, and both parties waive jury trial and class action rights.
""",
    },
    {
        "filename": "Healthcare_HIPAA_SOC2_DPA_MedCore.txt",
        "document_type": "compliance",
        "content": """DATA PROCESSING ADDENDUM & BUSINESS ASSOCIATE AGREEMENT (BAA)

Effective Date: March 1, 2026
Parties: MedCore Health Analytics Ltd. ("Covered Entity") and Veridian AI Diagnostics Inc. ("Business Associate").

1. REGULATORY SCOPE AND HIPAA COMPLIANCE
Business Associate processes Protected Health Information (PHI) strictly in accordance with HIPAA Privacy and Security Rules, GDPR Article 28, and ISO 27001 information security controls.

2. SECURITY CONTROLS AND ENCRYPTION
All PHI and personal data are encrypted using AES-256 at rest and TLS 1.3 in transit. Business Associate undergoes annual SOC 2 Type II audits and maintains immutable audit trails for 7 years to satisfy SOX and regulatory retention mandates.

3. BREACH NOTIFICATION AND INCIDENT RESPONSE
Business Associate shall notify Covered Entity within 24 hours of discovering any unauthorized access or security incident involving PHI, and cooperate fully with incident response and disaster recovery procedures.

4. LIABILITY AND TERMINATION
Liability for data breaches caused by gross negligence is capped at $5,000,000. Either party may terminate this Addendum upon 30 days written notice if a material breach remains uncured.

5. INTELLECTUAL PROPERTY
Covered Entity retains 100% ownership of all patient datasets and Background IP. No perpetual license is granted to Business Associate for model training on Covered Entity PHI.
""",
    },
    {
        "filename": "Series_B_Asset_Purchase_Agreement_NovaTech.txt",
        "document_type": "financial",
        "content": """ASSET PURCHASE AGREEMENT

This Asset Purchase Agreement is made effective February 10, 2026, between NovaTech Robotics Corp. ("Buyer") and Quantum Logistics Systems LLC ("Seller").

1. PURCHASE PRICE AND ESCROW
Total purchase consideration is $18,500,000, with $15,000,000 wired at closing and $3,500,000 held in escrow for 18 months. Payment of post-closing earnout milestones is due within Net 60 days of quarterly financial audit completion.

2. INTELLECTUAL PROPERTY ASSIGNMENT
Seller assigns all right, title, and interest in the acquired warehouse automation software, patents, and trademarks to Buyer on a perpetual, irrevocable basis, excluding Seller's pre-existing Background IP listed in Schedule B.

3. REPRESENTATIONS, AUDIT TRAILS, AND SOX CONTROLS
Seller warrants that all financial statements and internal controls comply with SOX audit trail requirements. Buyer may audit Seller's historical financial records for up to 5 years post-closing.

4. LIMITATION OF LIABILITY
Seller's total indemnification liability for breach of representations is capped at $3,500,000, except in cases of fraud or willful misconduct where liability is uncapped.

5. FORCE MAJEURE AND CLOSING CONDITIONS
Neither party shall be liable for delays caused by unforeseen force majeure events beyond reasonable control, provided written notice is delivered within 5 business days.
""",
    },
]


def seed_initial_corpus(db: Session) -> None:
    """Populate realistic enterprise contracts and pre-run 6-agent analysis if DB is empty."""
    existing = db.query(Document).count()
    if existing > 0:
        # Ensure in-memory hybrid indexes are warmed for existing documents
        doc_service = DocumentService(db)
        for doc in db.query(Document).all():
            doc_service.index_document(doc)
        return

    logger.info("Seeding initial enterprise document corpus (%d documents)...", len(_SAMPLE_DOCUMENTS))
    user = get_or_create_demo_user(db)
    doc_service = DocumentService(db)
    analysis_service = AnalysisService(db)

    for sample in _SAMPLE_DOCUMENTS:
        doc = doc_service.create_document(
            user_id=user.id,
            filename=sample["filename"],
            raw_bytes=sample["content"].encode("utf-8"),
            document_type=sample["document_type"],
        )
        analysis_service.run_multi_agent_analysis(document_id=doc.id, user_id=user.id)

    logger.info("Enterprise corpus seeded and analyzed successfully.")
