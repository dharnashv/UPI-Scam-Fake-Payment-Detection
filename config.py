import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
SAMPLES_DIR = BASE_DIR / "frontend" / "assets" / "samples"

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

class Settings:
    PROJECT_NAME: str = "UPI Scam & Fake Payment Detection System"
    VERSION: str = "2.0.0"
    API_V1_STR: str = "/api"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-upi-fraud-defense-key-992384")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 7 days
    
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'upi_scam.db'}")
    
    # Official Bank Handles list recognized by NPCI
    VALID_PSP_HANDLES: set = {
        # Google Pay
        "okaxis", "okhdfcbank", "okicici", "oksbi",
        # PhonePe
        "ybl", "ibl", "axl",
        # Paytm
        "paytm", "ptsbi", "pthdfc", "ptaxis",
        # BHIM / Banks
        "upi", "sbi", "hdfcbank", "icici", "axisbank", "kotak", "pnb", "barodampay",
        "indus", "federal", "cnrb", "unionbank", "boi", "idbi", "rbl", "aubank",
        # Amazon Pay / Cred / Others
        "apl", "rapl", "postbank", "fkaxis", "airtel", "jupiteraxis", "sliceaxis"
    }

    # High-Risk Suspicious Keywords in UPI handles / notes
    SUSPICIOUS_HANDLE_KEYWORDS: list = [
        "refund", "support", "helpdesk", "customer", "care", "helpline", "kyc",
        "lottery", "cashback", "reward", "prize", "bonus", "winner", "admin",
        "official", "verify", "agent", "executive", "service", "claim"
    ]

settings = Settings()
