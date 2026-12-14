import os
import uuid
import shutil
import hashlib
from pathlib import Path
from typing import Optional, List
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.config import UPLOADS_DIR, SAMPLES_DIR
from backend.app.auth import get_current_user_optional
from backend.app.engine.ocr_extractor import OCRExtractor
from backend.app.engine.rule_engine import FraudRuleEngine
from backend.app.engine.ml_engine import MLFraudClassifier

router = APIRouter(prefix="/scan", tags=["Screenshot Scan & OCR Engine"])

@router.get("/samples")
def get_sample_screenshots():
    """
    Returns list of bundled realistic test screenshots.
    """
    samples = [
        {
            "id": "sample_genuine_gpay",
            "title": "Legitimate Google Pay Transfer",
            "description": "Valid 12-digit UTR (409218390192), recognized HDFC handle, completed status.",
            "expected_verdict": "VERIFIED",
            "filename": "sample_genuine_gpay.png",
            "image_url": "/assets/samples/sample_genuine_gpay.png"
        },
        {
            "id": "sample_fake_paytm_spoof",
            "title": "FakePay / Spoof Paytm App Proof",
            "description": "Forged 8-digit Ref ID (98124912) and fake generator watermark.",
            "expected_verdict": "FAKE_FRAUD",
            "filename": "sample_fake_paytm_spoof.png",
            "image_url": "/assets/samples/sample_fake_paytm_spoof.png"
        },
        {
            "id": "sample_phonepe_phishing",
            "title": "Phishing PhonePe Support Screenshot",
            "description": "Dummy UTR (123456789012) and scam keyword handle 'sbi_kyc_refund@ybl'.",
            "expected_verdict": "FAKE_FRAUD",
            "filename": "sample_phonepe_phishing.png",
            "image_url": "/assets/samples/sample_phonepe_phishing.png"
        },
        {
            "id": "sample_reverse_qr_scam",
            "title": "Disguised Reverse QR 'Collect Request'",
            "description": "Debit request tricked as 'Scan to receive refund'.",
            "expected_verdict": "FAKE_FRAUD",
            "filename": "sample_reverse_qr_scam.png",
            "image_url": "/assets/samples/sample_reverse_qr_scam.png"
        }
    ]
    return samples

@router.post("/upload")
async def upload_and_scan_screenshot(
    file: Optional[UploadFile] = File(None),
    sample_id: Optional[str] = Form(None),
    current_user: Optional[models.User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Uploads a screenshot image (or selects a sample), extracts OCR text,
    runs forensic rule validation and ML inference, and generates risk report.
    """
    target_path = None
    original_filename = ""
    file_size = 0
    mime_type = "image/png"

    if sample_id:
        # Load pre-bundled sample image
        sample_file = SAMPLES_DIR / f"{sample_id}.png"
        if not sample_file.exists():
            raise HTTPException(status_code=404, detail="Sample screenshot not found")
        
        unique_name = f"sample_{uuid.uuid4().hex[:8]}_{sample_file.name}"
        target_path = UPLOADS_DIR / unique_name
        shutil.copyfile(sample_file, target_path)
        original_filename = sample_file.name
        file_size = os.path.getsize(target_path)
    elif file:
        original_filename = file.filename
        mime_type = file.content_type or "image/png"
        ext = Path(original_filename).suffix or ".png"
        unique_name = f"scan_{uuid.uuid4().hex[:10]}{ext}"
        target_path = UPLOADS_DIR / unique_name

        with open(target_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        file_size = os.path.getsize(target_path)
    else:
        raise HTTPException(status_code=400, detail="No screenshot file or sample_id provided")

    # 1. Compute file hash
    with open(target_path, "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    # 2. Extract EXIF metadata
    exif_meta = OCRExtractor.extract_exif_metadata(str(target_path))

    # 3. Save Screenshot record
    user_id = current_user.id if current_user else None
    screenshot_rec = models.UploadedScreenshot(
        user_id=user_id,
        filename=original_filename,
        file_path=str(target_path.relative_to(UPLOADS_DIR.parent)),
        file_size=file_size,
        mime_type=mime_type,
        file_hash=file_hash,
        exif_data=exif_meta
    )
    db.add(screenshot_rec)
    db.commit()
    db.refresh(screenshot_rec)

    # 4. OCR text extraction & parsing
    raw_text = OCRExtractor.extract_text(str(target_path))
    parsed_fields = OCRExtractor.parse_transaction_details(raw_text)

    # Save OCR result
    ocr_rec = models.OCRResult(
        screenshot_id=screenshot_rec.id,
        raw_text=raw_text,
        parsed_amount=parsed_fields.get("amount"),
        parsed_vpa=parsed_fields.get("receiver_vpa"),
        parsed_receiver_name=parsed_fields.get("receiver_name"),
        parsed_sender_vpa=parsed_fields.get("sender_vpa"),
        parsed_utr=parsed_fields.get("utr_number"),
        parsed_date=parsed_fields.get("transaction_date"),
        parsed_app=parsed_fields.get("app_detected"),
        confidence_score=85.0
    )
    db.add(ocr_rec)
    db.commit()
    db.refresh(ocr_rec)

    # 5. Load blacklisted VPAs from database
    blacklists = db.query(models.BlacklistVPA.vpa).filter(models.BlacklistVPA.vpa.isnot(None)).all()
    blacklist_set = {b[0].lower() for b in blacklists if b[0]}

    # 6. Run Forensic Rule-Based Engine
    rule_results = FraudRuleEngine.evaluate_transaction(
        extracted_data=parsed_fields,
        exif_data=exif_meta,
        blacklisted_vpas=blacklist_set
    )

    # 7. Run Machine Learning Risk Scorer
    ml_results = MLFraudClassifier.predict_fraud_probability(
        extracted_data=parsed_fields,
        exif_data=exif_meta,
        rule_results=rule_results
    )

    # Combine & finalize scores
    final_risk_score = rule_results["risk_score"]
    # If ML predicts very high fraud probability, raise risk accordingly
    if ml_results.get("ml_fraud_probability", 0) > 75 and final_risk_score < 60:
        final_risk_score = max(final_risk_score, 65.0)
        rule_results["risk_level"] = "FAKE_FRAUD"
        rule_results["is_fake"] = True

    # 8. Save FraudAnalysis record
    analysis_rec = models.FraudAnalysis(
        screenshot_id=screenshot_rec.id,
        user_id=user_id,
        risk_score=final_risk_score,
        risk_level=rule_results["risk_level"],
        is_fake=rule_results["is_fake"],
        verdict_title=rule_results["verdict_title"],
        rules_triggered=rule_results["rules_triggered"],
        risk_factors=rule_results["risk_factors"],
        ml_prediction=ml_results,
        extracted_data=parsed_fields,
        safety_guidelines=rule_results["safety_guidelines"]
    )
    db.add(analysis_rec)

    # 9. Record Transaction in ledger
    txn_rec = models.Transaction(
        user_id=user_id,
        utr_number=parsed_fields.get("utr_number"),
        amount=parsed_fields.get("amount") or 0.0,
        receiver_vpa=parsed_fields.get("receiver_vpa"),
        receiver_name=parsed_fields.get("receiver_name"),
        app_name=parsed_fields.get("app_detected") or "UPI",
        timestamp_str=parsed_fields.get("transaction_date"),
        status=parsed_fields.get("payment_status") or "SUCCESS",
        is_flagged=rule_results["is_fake"],
        risk_score=final_risk_score
    )
    db.add(txn_rec)
    db.commit()
    db.refresh(analysis_rec)

    # Build web image path
    rel_path = f"/data/uploads/{target_path.name}"

    return {
        "scan_id": analysis_rec.id,
        "screenshot_id": screenshot_rec.id,
        "filename": original_filename,
        "image_url": rel_path,
        "risk_score": final_risk_score,
        "risk_level": rule_results["risk_level"],
        "is_fake": rule_results["is_fake"],
        "verdict_title": rule_results["verdict_title"],
        "verdict_summary": rule_results["verdict_summary"],
        "extracted_data": parsed_fields,
        "rules_triggered": rule_results["rules_triggered"],
        "risk_factors": rule_results["risk_factors"],
        "ml_prediction": ml_results,
        "safety_guidelines": rule_results["safety_guidelines"],
        "created_at": analysis_rec.created_at.isoformat()
    }

@router.post("/manual-analyze")
def manual_analyze_transaction(
    req: schemas.ManualAnalysisRequest,
    current_user: Optional[models.User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Directly evaluates manually entered transaction parameters.
    """
    fields = {
        "amount": req.amount,
        "receiver_name": req.receiver_name,
        "receiver_vpa": req.receiver_vpa,
        "sender_vpa": None,
        "utr_number": req.utr_number,
        "transaction_date": req.transaction_date,
        "app_detected": req.app_name or "UPI",
        "payment_status": req.payment_status or "SUCCESS",
        "raw_text": req.raw_text or f"Paid to {req.receiver_name} ₹{req.amount} UTR {req.utr_number}"
    }

    blacklists = db.query(models.BlacklistVPA.vpa).filter(models.BlacklistVPA.vpa.isnot(None)).all()
    blacklist_set = {b[0].lower() for b in blacklists if b[0]}

    rule_results = FraudRuleEngine.evaluate_transaction(
        extracted_data=fields,
        exif_data={},
        blacklisted_vpas=blacklist_set
    )

    ml_results = MLFraudClassifier.predict_fraud_probability(
        extracted_data=fields,
        exif_data={},
        rule_results=rule_results
    )

    user_id = current_user.id if current_user else None
    analysis_rec = models.FraudAnalysis(
        screenshot_id=None,
        user_id=user_id,
        risk_score=rule_results["risk_score"],
        risk_level=rule_results["risk_level"],
        is_fake=rule_results["is_fake"],
        verdict_title=rule_results["verdict_title"],
        rules_triggered=rule_results["rules_triggered"],
        risk_factors=rule_results["risk_factors"],
        ml_prediction=ml_results,
        extracted_data=fields,
        safety_guidelines=rule_results["safety_guidelines"]
    )
    db.add(analysis_rec)
    db.commit()
    db.refresh(analysis_rec)

    return {
        "scan_id": analysis_rec.id,
        "risk_score": rule_results["risk_score"],
        "risk_level": rule_results["risk_level"],
        "is_fake": rule_results["is_fake"],
        "verdict_title": rule_results["verdict_title"],
        "verdict_summary": rule_results["verdict_summary"],
        "extracted_data": fields,
        "rules_triggered": rule_results["rules_triggered"],
        "risk_factors": rule_results["risk_factors"],
        "ml_prediction": ml_results,
        "safety_guidelines": rule_results["safety_guidelines"],
        "created_at": analysis_rec.created_at.isoformat()
    }
