from fastapi import APIRouter, HTTPException, UploadFile, File
from backend.app import schemas
from backend.app.engine.qr_analyzer import QRAnalyzer

router = APIRouter(prefix="/qr", tags=["QR Code Security Analyzer"])

@router.post("/analyze", response_model=schemas.QRAnalysisResponse)
def analyze_qr_code(req: schemas.QRAnalysisRequest):
    """
    Analyzes a UPI QR payload (e.g. upi://pay?pa=...&pn=...) to detect
    Reverse-QR scam intent, unauthorized debits, and phishing VPAs.
    """
    if not req.qr_payload:
        raise HTTPException(status_code=400, detail="QR payload cannot be empty")

    results = QRAnalyzer.analyze_qr_security(req.qr_payload)
    return results
