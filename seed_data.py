import datetime
from sqlalchemy.orm import Session
from backend.app import models
from backend.app.auth import get_password_hash

def seed_initial_data(db: Session):
    """
    Seeds initial admin, test users, known blacklisted VPAs, and sample fraud reports.
    """
    # 1. Seed Admin
    admin_user = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin_user:
        admin_user = models.User(
            username="admin",
            email="admin@upiscamdefense.org",
            hashed_password=get_password_hash("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)

    # 2. Seed Demo User
    demo_user = db.query(models.User).filter(models.User.username == "demo_user").first()
    if not demo_user:
        demo_user = models.User(
            username="demo_user",
            email="demo@user.com",
            hashed_password=get_password_hash("demo123"),
            full_name="Rajesh Verma (Merchant)",
            role="user",
            is_active=True
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

    # 3. Seed Blacklisted VPAs & Scam Numbers
    blacklist_samples = [
        {"vpa": "sbi_kyc_refund@ybl", "phone": "9876543210", "category": "Fake Bank KYC", "severity": "CRITICAL", "notes": "Impersonates SBI customer care asking for APK download"},
        {"vpa": "paytm_cashback_reward@paytm", "phone": "9123456780", "category": "Lottery / Reward", "severity": "HIGH", "notes": "Sends fake reward links via SMS and Telegram"},
        {"vpa": "olx_army_buyer@okaxis", "phone": "9988776655", "category": "Reverse QR Scam", "severity": "CRITICAL", "notes": "Pretends to be army personnel buying furniture on OLX, sends QR to scan"},
        {"vpa": "amazon_refund_helpdesk@okhdfcbank", "phone": "8877665544", "category": "Fake Customer Care", "severity": "HIGH", "notes": "Fake Google Ads customer support number scam"},
        {"vpa": "airtel_5g_activation@upi", "phone": "7766554433", "category": "Phishing VPA", "severity": "CRITICAL", "notes": "Claims to upgrade SIM to 5G and demands test UPI payment"},
        {"vpa": "electricity_bill_support@ibl", "phone": "9823415678", "category": "Bill Disconnection Scam", "severity": "CRITICAL", "notes": "Sends SMS claiming power will be disconnected at 9:30 PM"},
    ]

    for item in blacklist_samples:
        existing = db.query(models.BlacklistVPA).filter(models.BlacklistVPA.vpa == item["vpa"]).first()
        if not existing:
            b_item = models.BlacklistVPA(
                vpa=item["vpa"],
                phone=item["phone"],
                category=item["category"],
                severity=item["severity"],
                report_count=3,
                added_by="National Cyber Crime Database",
                notes=item["notes"]
            )
            db.add(b_item)
    db.commit()

    # 4. Seed Sample Fraud Reports
    sample_reports = [
        {
            "reported_vpa": "olx_army_buyer@okaxis",
            "reported_phone": "9988776655",
            "scam_type": "Reverse QR Scam",
            "scam_amount": 12500.0,
            "description": "Scammer messaged on OLX to buy sofa. Sent a QR code claiming 'Scan this to receive advance payment'. When scanned, ₹12,500 was debited.",
            "status": "APPROVED"
        },
        {
            "reported_vpa": "sbi_kyc_refund@ybl",
            "reported_phone": "9876543210",
            "scam_type": "Fake Payment Screenshot",
            "scam_amount": 4999.0,
            "description": "Customer showed a screenshot of ₹4,999 paid on PhonePe. But no SMS was received and bank balance did not update. UTR was 123456789012.",
            "status": "APPROVED"
        }
    ]

    if db.query(models.FraudReport).count() == 0:
        for rep in sample_reports:
            r = models.FraudReport(
                reported_by_user_id=demo_user.id,
                reported_vpa=rep["reported_vpa"],
                reported_phone=rep["reported_phone"],
                scam_type=rep["scam_type"],
                scam_amount=rep["scam_amount"],
                description=rep["description"],
                status=rep["status"]
            )
            db.add(r)
        db.commit()
