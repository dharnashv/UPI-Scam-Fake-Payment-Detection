from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app import models
from backend.app.auth import get_current_user_optional

router = APIRouter(prefix="/history", tags=["Scan History"])

@router.get("")
def get_scan_history(
    risk_filter: Optional[str] = Query(None, description="VERIFIED, SUSPICIOUS, FAKE_FRAUD"),
    search: Optional[str] = Query(None, description="Search term for VPA, UTR, or Name"),
    limit: int = Query(50, le=100),
    current_user: Optional[models.User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Returns scan history list with risk levels, extracted data, and timestamps.
    """
    query = db.query(models.FraudAnalysis)
    if current_user:
        query = query.filter(models.FraudAnalysis.user_id == current_user.id)
    
    if risk_filter:
        query = query.filter(models.FraudAnalysis.risk_level == risk_filter.upper())

    analyses = query.order_by(models.FraudAnalysis.created_at.desc()).limit(limit).all()
    
    results = []
    for a in analyses:
        ext = a.extracted_data or {}
        # Apply text search if requested
        if search:
            s = search.lower()
            vpa = (ext.get("receiver_vpa") or "").lower()
            name = (ext.get("receiver_name") or "").lower()
            utr = (ext.get("utr_number") or "").lower()
            if s not in vpa and s not in name and s not in utr:
                continue

        img_url = None
        if a.screenshot:
            img_url = f"/data/uploads/{a.screenshot.filename}"

        results.append({
            "id": a.id,
            "risk_score": a.risk_score,
            "risk_level": a.risk_level,
            "is_fake": a.is_fake,
            "verdict_title": a.verdict_title,
            "extracted_data": ext,
            "rules_count": len(a.rules_triggered or []),
            "created_at": a.created_at.isoformat(),
            "image_url": img_url
        })
    return results

@router.delete("/{analysis_id}")
def delete_scan_record(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    analysis = db.query(models.FraudAnalysis).filter(models.FraudAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Scan record not found")
    db.delete(analysis)
    db.commit()
    return {"message": "Record deleted successfully"}
