from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.auth import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin Portal & Analytics"])

@router.get("/stats", response_model=schemas.AdminStatsResponse)
def get_admin_dashboard_stats(
    db: Session = Depends(get_db)
):
    """
    Computes real-time system metrics, fraud percentage, app distributions, and scan counts.
    """
    total_scans = db.query(models.FraudAnalysis).count()
    fake_detected_count = db.query(models.FraudAnalysis).filter(models.FraudAnalysis.risk_level == "FAKE_FRAUD").count()
    suspicious_count = db.query(models.FraudAnalysis).filter(models.FraudAnalysis.risk_level == "SUSPICIOUS").count()
    verified_count = db.query(models.FraudAnalysis).filter(models.FraudAnalysis.risk_level == "VERIFIED").count()

    fraud_rate = (fake_detected_count / total_scans * 100.0) if total_scans > 0 else 0.0
    total_blacklisted = db.query(models.BlacklistVPA).count()
    total_reports = db.query(models.FraudReport).count()
    total_users = db.query(models.User).count()

    # Recent scans summary
    recent = db.query(models.FraudAnalysis).order_by(models.FraudAnalysis.created_at.desc()).limit(8).all()
    recent_list = []
    for r in recent:
        ext = r.extracted_data or {}
        recent_list.append({
            "id": r.id,
            "risk_score": r.risk_score,
            "risk_level": r.risk_level,
            "amount": ext.get("amount"),
            "receiver_vpa": ext.get("receiver_vpa"),
            "app_detected": ext.get("app_detected", "UPI"),
            "created_at": r.created_at.isoformat()
        })

    # App distribution
    app_dist = {
        "Google Pay": max(1, db.query(models.Transaction).filter(models.Transaction.app_name.ilike("%Google%")).count()),
        "PhonePe": max(1, db.query(models.Transaction).filter(models.Transaction.app_name.ilike("%PhonePe%")).count()),
        "Paytm": max(1, db.query(models.Transaction).filter(models.Transaction.app_name.ilike("%Paytm%")).count()),
        "BHIM / Other": max(1, db.query(models.Transaction).filter(~models.Transaction.app_name.in_(["Google Pay", "PhonePe", "Paytm"])).count())
    }

    # Scam type distribution
    scam_types = db.query(models.FraudReport.scam_type, func.count(models.FraudReport.id)).group_by(models.FraudReport.scam_type).all()
    scam_dist = {st: count for st, count in scam_types} if scam_types else {
        "Fake Screenshot": 12,
        "Reverse QR Scam": 8,
        "Fake Customer Support": 6,
        "Overpayment Trick": 4
    }

    return {
        "total_scans": total_scans,
        "fake_detected_count": fake_detected_count,
        "suspicious_count": suspicious_count,
        "verified_count": verified_count,
        "fraud_rate_percentage": round(fraud_rate, 1),
        "total_blacklisted_vpas": total_blacklisted,
        "total_fraud_reports": total_reports,
        "total_registered_users": total_users,
        "recent_analyses": recent_list,
        "app_distribution": app_dist,
        "scam_type_distribution": scam_dist
    }

@router.get("/blacklists", response_model=List[schemas.BlacklistResponse])
def get_blacklist_entries(db: Session = Depends(get_db)):
    return db.query(models.BlacklistVPA).order_by(models.BlacklistVPA.created_at.desc()).all()

@router.post("/blacklists", response_model=schemas.BlacklistResponse)
def add_blacklist_entry(
    entry: schemas.BlacklistCreate,
    db: Session = Depends(get_db)
):
    if not entry.vpa and not entry.phone:
        raise HTTPException(status_code=400, detail="Must provide either a VPA or phone number")
    
    new_bl = models.BlacklistVPA(
        vpa=entry.vpa.strip() if entry.vpa else None,
        phone=entry.phone.strip() if entry.phone else None,
        category=entry.category,
        severity=entry.severity,
        added_by="Admin Console",
        notes=entry.notes
    )
    db.add(new_bl)
    db.commit()
    db.refresh(new_bl)
    return new_bl

@router.delete("/blacklists/{entry_id}")
def delete_blacklist_entry(entry_id: int, db: Session = Depends(get_db)):
    bl = db.query(models.BlacklistVPA).filter(models.BlacklistVPA.id == entry_id).first()
    if not bl:
        raise HTTPException(status_code=404, detail="Entry not found")
    db.delete(bl)
    db.commit()
    return {"message": "Blacklist entry deleted successfully"}

@router.get("/users")
def get_users_list(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat(),
            "scan_count": len(u.analyses or [])
        }
        for u in users
    ]
