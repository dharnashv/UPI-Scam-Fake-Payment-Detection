from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- Auth Schemas ---
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = "UPI User"

class UserLogin(BaseModel):
    username_or_email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None


# --- Scan & OCR Schemas ---
class ExtractedData(BaseModel):
    amount: Optional[float] = None
    receiver_name: Optional[str] = None
    receiver_vpa: Optional[str] = None
    sender_vpa: Optional[str] = None
    utr_number: Optional[str] = None
    transaction_date: Optional[str] = None
    app_detected: Optional[str] = None
    payment_status: Optional[str] = None
    raw_text: Optional[str] = None

class RiskFactorBreakdown(BaseModel):
    utr_score: float = 0.0
    vpa_score: float = 0.0
    app_signature_score: float = 0.0
    timestamp_score: float = 0.0
    amount_score: float = 0.0
    visual_layout_score: float = 0.0
    blacklist_score: float = 0.0

class RuleViolation(BaseModel):
    code: str
    severity: str # CRITICAL, HIGH, MEDIUM, LOW, INFO
    title: str
    description: str

class FraudAnalysisResponse(BaseModel):
    scan_id: int
    risk_score: float
    risk_level: str # VERIFIED, SUSPICIOUS, FAKE_FRAUD
    is_fake: bool
    verdict_title: str
    verdict_summary: str
    extracted_data: ExtractedData
    rules_triggered: List[RuleViolation]
    risk_factors: Dict[str, float]
    ml_confidence: Optional[float] = None
    safety_guidelines: List[str]
    created_at: datetime
    image_url: Optional[str] = None

class ManualAnalysisRequest(BaseModel):
    amount: float
    receiver_vpa: str
    receiver_name: Optional[str] = "Receiver"
    utr_number: Optional[str] = None
    transaction_date: Optional[str] = None
    app_name: Optional[str] = "Google Pay"
    payment_status: Optional[str] = "Success"
    raw_text: Optional[str] = None


# --- QR Code Schemas ---
class QRAnalysisRequest(BaseModel):
    qr_payload: Optional[str] = None # upi://pay?...

class QRAnalysisResponse(BaseModel):
    is_valid_upi_qr: bool
    is_suspicious: bool
    risk_level: str # SAFE, SUSPICIOUS, DANGEROUS_COLLECT_REQUEST
    qr_type: str # PAY_MERCHANT, PEER_TO_PEER, COLLECT_REQUEST (FRAUD TRICK)
    parsed_params: Dict[str, Any]
    warning_messages: List[str]
    advice: str


# --- Blacklist & Search Schemas ---
class BlacklistCreate(BaseModel):
    vpa: Optional[str] = None
    phone: Optional[str] = None
    category: str = "Fake Support"
    severity: str = "HIGH"
    notes: Optional[str] = None

class BlacklistResponse(BaseModel):
    id: int
    vpa: Optional[str]
    phone: Optional[str]
    category: str
    severity: str
    report_count: int
    added_by: str
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class UPISearchResponse(BaseModel):
    query: str
    is_blacklisted: bool
    blacklist_details: Optional[BlacklistResponse] = None
    report_count: int = 0
    risk_level: str # CLEAN, CAUTION, HIGH_RISK
    vpa_syntax_valid: bool
    handle_registered_psp: bool
    reasons: List[str]


# --- Fraud Reports Schemas ---
class FraudReportCreate(BaseModel):
    reported_vpa: Optional[str] = None
    reported_phone: Optional[str] = None
    scam_type: str
    scam_amount: float = 0.0
    description: str

class FraudReportResponse(BaseModel):
    id: int
    reported_vpa: Optional[str]
    reported_phone: Optional[str]
    scam_type: str
    scam_amount: float
    description: str
    status: str
    created_at: datetime
    reporter_username: Optional[str] = None

    class Config:
        from_attributes = True


# --- Admin Stats Schemas ---
class AdminStatsResponse(BaseModel):
    total_scans: int
    fake_detected_count: int
    suspicious_count: int
    verified_count: int
    fraud_rate_percentage: float
    total_blacklisted_vpas: int
    total_fraud_reports: int
    total_registered_users: int
    recent_analyses: List[Dict[str, Any]]
    app_distribution: Dict[str, int]
    scam_type_distribution: Dict[str, int]
