from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.engine.upi_validator import UPIValidator

router = APIRouter(prefix="/lookup", tags=["UPI Blacklist & Directory Lookup"])

@router.get("/search", response_model=schemas.UPISearchResponse)
def lookup_upi_or_phone(
    query: str = Query(..., min_length=3, description="UPI ID (e.g. user@okaxis) or 10-digit Phone Number"),
    db: Session = Depends(get_db)
):
    """
    Checks if a UPI ID or Phone Number is flagged in the cybercrime blacklist database
    and evaluates VPA syntax & handle registration.
    """
    query_clean = query.strip()
    reasons = []

    # Check blacklist match
    blacklist_match = db.query(models.BlacklistVPA).filter(
        (models.BlacklistVPA.vpa.ilike(query_clean)) | 
        (models.BlacklistVPA.phone == query_clean)
    ).first()

    # Check reported fraud count
    report_count = db.query(models.FraudReport).filter(
        (models.FraudReport.reported_vpa.ilike(query_clean)) | 
        (models.FraudReport.reported_phone == query_clean)
    ).count()

    is_blacklisted = blacklist_match is not None or report_count >= 2

    # VPA validation
    vpa_syntax_valid = False
    handle_registered_psp = False
    
    if "@" in query_clean:
        vpa_check = UPIValidator.validate_vpa(query_clean)
        vpa_syntax_valid = vpa_check["is_valid_format"]
        handle_registered_psp = vpa_check["is_recognized_psp"]
        if vpa_check.get("reasons"):
            reasons.extend(vpa_check["reasons"])
    else:
        # Check if 10-digit phone
        digits = "".join(c for c in query_clean if c.isdigit())
        if len(digits) == 10:
            reasons.append("Searched as a 10-digit mobile number.")
        else:
            reasons.append("Query is neither a valid UPI VPA nor a 10-digit phone number.")

    # Determine risk level
    if is_blacklisted:
        risk_level = "HIGH_RISK"
        reasons.insert(0, "🚨 MATCH FOUND in Fraud & Cybercrime Blacklist!")
    elif not handle_registered_psp and "@" in query_clean:
        risk_level = "CAUTION"
        reasons.append("⚠️ Bank handle is unverified or uncommon.")
    elif report_count == 1:
        risk_level = "CAUTION"
        reasons.append("⚠️ 1 unconfirmed user report exists for this identifier.")
    else:
        risk_level = "CLEAN"
        reasons.append("✅ No known scam reports found in the intelligence database.")

    return {
        "query": query_clean,
        "is_blacklisted": is_blacklisted,
        "blacklist_details": blacklist_match,
        "report_count": report_count,
        "risk_level": risk_level,
        "vpa_syntax_valid": vpa_syntax_valid,
        "handle_registered_psp": handle_registered_psp,
        "reasons": reasons
    }
