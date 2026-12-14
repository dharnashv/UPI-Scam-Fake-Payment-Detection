import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.orm import relationship
from backend.app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), default="UPI User")
    role = Column(String(20), default="user") # 'user' or 'admin'
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    screenshots = relationship("UploadedScreenshot", back_populates="user", cascade="all, delete-orphan")
    analyses = relationship("FraudAnalysis", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("FraudReport", back_populates="reporter", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class UploadedScreenshot(Base):
    __tablename__ = "uploaded_screenshots"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Nullable for guest/demo scans
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, default=0) # in bytes
    mime_type = Column(String(50), default="image/png")
    file_hash = Column(String(64), index=True) # SHA-256 hash for duplicate check
    exif_data = Column(JSON, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="screenshots")
    ocr_result = relationship("OCRResult", back_populates="screenshot", uselist=False, cascade="all, delete-orphan")
    fraud_analysis = relationship("FraudAnalysis", back_populates="screenshot", uselist=False, cascade="all, delete-orphan")


class OCRResult(Base):
    __tablename__ = "ocr_results"

    id = Column(Integer, primary_key=True, index=True)
    screenshot_id = Column(Integer, ForeignKey("uploaded_screenshots.id"), nullable=False)
    raw_text = Column(Text, nullable=True)
    parsed_amount = Column(Float, nullable=True)
    parsed_vpa = Column(String(100), nullable=True)
    parsed_receiver_name = Column(String(100), nullable=True)
    parsed_sender_vpa = Column(String(100), nullable=True)
    parsed_utr = Column(String(50), nullable=True)
    parsed_date = Column(String(50), nullable=True)
    parsed_app = Column(String(50), nullable=True) # PhonePe, Google Pay, Paytm, BHIM, etc.
    confidence_score = Column(Float, default=0.0)
    bounding_boxes_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    screenshot = relationship("UploadedScreenshot", back_populates="ocr_result")


class FraudAnalysis(Base):
    __tablename__ = "fraud_analyses"

    id = Column(Integer, primary_key=True, index=True)
    screenshot_id = Column(Integer, ForeignKey("uploaded_screenshots.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    risk_score = Column(Float, default=0.0) # 0 to 100
    risk_level = Column(String(30), default="VERIFIED") # VERIFIED, SUSPICIOUS, FAKE_FRAUD
    is_fake = Column(Boolean, default=False)
    verdict_title = Column(String(100), default="Payment Verified")
    
    # Detailed diagnostic breakdown
    rules_triggered = Column(JSON, default=list) # List of triggered rule descriptions
    risk_factors = Column(JSON, default=dict) # breakdown scores: utr_score, vpa_score, layout_score, etc.
    ml_prediction = Column(JSON, nullable=True) # ML model output & probability
    extracted_data = Column(JSON, default=dict) # snapshot of parsed payload
    safety_guidelines = Column(JSON, default=list) # tailored safety steps
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    screenshot = relationship("UploadedScreenshot", back_populates="fraud_analysis")
    user = relationship("User", back_populates="analyses")


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    utr_number = Column(String(50), index=True, nullable=True)
    amount = Column(Float, nullable=False, default=0.0)
    sender_vpa = Column(String(100), nullable=True)
    receiver_vpa = Column(String(100), nullable=True)
    receiver_name = Column(String(100), nullable=True)
    app_name = Column(String(50), default="UPI")
    timestamp_str = Column(String(100), nullable=True)
    status = Column(String(30), default="SUCCESS")
    is_flagged = Column(Boolean, default=False)
    risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class FraudReport(Base):
    __tablename__ = "fraud_reports"

    id = Column(Integer, primary_key=True, index=True)
    reported_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    reported_vpa = Column(String(100), index=True, nullable=True)
    reported_phone = Column(String(20), index=True, nullable=True)
    scam_type = Column(String(100), nullable=False) # Fake Screenshot, Reverse QR, Phishing VPA, Overpayment Fraud, etc.
    scam_amount = Column(Float, default=0.0)
    description = Column(Text, nullable=False)
    evidence_image_path = Column(String(500), nullable=True)
    status = Column(String(30), default="APPROVED") # PENDING, APPROVED, REJECTED
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    reporter = relationship("User", back_populates="reports")


class BlacklistVPA(Base):
    __tablename__ = "blacklist_vpas"

    id = Column(Integer, primary_key=True, index=True)
    vpa = Column(String(100), unique=True, index=True, nullable=True)
    phone = Column(String(20), index=True, nullable=True)
    category = Column(String(50), default="Fake Customer Support") # QR Scam, Spoof App, Lottery Scam, etc.
    severity = Column(String(20), default="HIGH") # LOW, MEDIUM, HIGH, CRITICAL
    report_count = Column(Integer, default=1)
    added_by = Column(String(50), default="System")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(30), default="info") # alert, warning, info, success
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="notifications")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    action = Column(String(100), nullable=False)
    ip_address = Column(String(50), default="127.0.0.1")
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
