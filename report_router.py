from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.auth import get_current_user_optional

router = APIRouter(prefix="/reports", tags=["Fraud Reports & Community Intelligence"])

@router.post("/submit", response_model=schemas.FraudReportResponse)
def submit_fraud_report(
    report_in: schemas.FraudReportCreate,
    current_user: Optional[models.User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Submits a new scam / fake payment report to protect other merchants and users.
    """
    if not report_in.reported_vpa and not report_in.reported_phone:
        raise HTTPException(status_code=400, detail="Must provide at least a suspicious UPI ID or Phone number")

    user_id = current_user.id if current_user else None
    
    new_report = models.FraudReport(
        reported_by_user_id=user_id,
        reported_vpa=report_in.reported_vpa.strip() if report_in.reported_vpa else None,
        reported_phone=report_in.reported_phone.strip() if report_in.reported_phone else None,
        scam_type=report_in.scam_type,
        scam_amount=report_in.scam_amount,
        description=report_in.description,
        status="APPROVED" # Auto-publish for community defense
    )
    db.add(new_report)

    # Automatically add or update Blacklist entry
    if report_in.reported_vpa:
        existing_bl = db.query(models.BlacklistVPA).filter(models.BlacklistVPA.vpa == report_in.reported_vpa).first()
        if existing_bl:
            existing_bl.report_count += 1
        else:
            bl_entry = models.BlacklistVPA(
                vpa=report_in.reported_vpa,
                phone=report_in.reported_phone,
                category=report_in.scam_type,
                severity="HIGH",
                report_count=1,
                added_by="Community Report",
                notes=report_in.description[:200]
            )
            db.add(bl_entry)

    db.commit()
    db.refresh(new_report)

    reporter_username = current_user.username if current_user else "Anonymous Citizen"
    return schemas.FraudReportResponse(
        id=new_report.id,
        reported_vpa=new_report.reported_vpa,
        reported_phone=new_report.reported_phone,
        scam_type=new_report.scam_type,
        scam_amount=new_report.scam_amount,
        description=new_report.description,
        status=new_report.status,
        created_at=new_report.created_at,
        reporter_username=reporter_username
    )

@router.get("/recent", response_model=List[schemas.FraudReportResponse])
def get_recent_reports(
    limit: int = Query(20, le=50),
    db: Session = Depends(get_db)
):
    """
    Returns the latest verified community fraud alerts.
    """
    reports = db.query(models.FraudReport).order_by(models.FraudReport.created_at.desc()).limit(limit).all()
    out = []
    for r in reports:
        username = r.reporter.username if r.reporter else "Verified Citizen"
        out.append(schemas.FraudReportResponse(
            id=r.id,
            reported_vpa=r.reported_vpa,
            reported_phone=r.reported_phone,
            scam_type=r.scam_type,
            scam_amount=r.scam_amount,
            description=r.description,
            status=r.status,
            created_at=r.created_at,
            reporter_username=username
        ))
    return out
