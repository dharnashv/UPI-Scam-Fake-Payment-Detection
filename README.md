# 🛡️ UPI Scam & Fake Payment Detection System

> **AI-Powered Cyber Defense & OCR Transaction Verification Platform**  
> *A full-stack College CSE Final Year / Capstone Cybersecurity, Database, Machine Learning & Web Development Project.*

---

## 📌 1. Project Overview & Problem Statement

Unified Payments Interface (**UPI**) powers billions of transactions across India. However, cybercriminals and fraudsters exploit merchants and ordinary citizens using sophisticated tricks:
1. **Fake Payment Screenshots & Spoof Apps**: Android APKs (e.g. *FakePay, Paytm Spoon*) generate counterfeit "Payment Successful" screens with fake 8-digit transaction IDs and spoofed fonts.
2. **Reverse QR Scams (Scan-to-Receive Trap)**: Scammers send victims a `upi://pay` QR code on OLX/WhatsApp claiming *"Scan this QR code and enter your PIN to receive money"*. In reality, scanning debits money from the victim!
3. **Phishing VPAs & Fake Support**: Handles like `sbi_kyc_refund@ybl` or `paytm_helpline@okaxis` used to impersonate official institutions.
4. **SMS / Notification Spoofing**: Sending fake bank SMS claiming money was credited.

### 💡 Proposed Solution:
This project delivers a **full-stack automated fraud detection platform** that analyzes uploaded screenshots, decodes OCR text parameters, tests against 15+ forensic banking rules, evaluates an ensemble **Scikit-Learn Machine Learning Classifier**, inspects QR payloads, and provides immediate **Verified / Suspicious / Fake Fraud** verdicts with forensic breakdowns and actionable safety steps.

---

## 🏛️ 2. System Architecture

```
                                  [ User / Merchant UI ]
                                            │
               ┌────────────────────────────┼───────────────────────────┐
               ▼                            ▼                           ▼
      [ Screenshot Upload ]         [ QR Code Payload ]        [ VPA / Phone Search ]
               │                            │                           │
               ▼                            ▼                           ▼
     [ PIL / OCR Extractor ]        [ QR Analyzer Engine ]    [ Blacklist Database ]
               │                            │                           │
               ▼                            │                           │
  [ Regex Parameter Parser ]                │                           │
  (Amount, UTR, VPA, Date, App)             │                           │
               │                            │                           │
               ▼                            │                           │
 ┌─────────────────────────────┐            │                           │
 │  15+ Heuristic Rule Engine  │            │                           │
 │ (UTR digits, Handle checks, │            │                           │
 │  EXIF Tamper, Spoof marks)  │            │                           │
 └─────────────┬───────────────┘            │                           │
               │                            │                           │
               ▼                            │                           │
 ┌─────────────────────────────┐            │                           │
 │ Scikit-Learn ML Classifier  │            │                           │
 │  (Random Forest 12-vector)  │            │                           │
 └─────────────┬───────────────┘            │                           │
               │                            │                           │
               ▼                            ▼                           ▼
        ┌───────────────────────────────────────────────────────────────┐
        │                 Risk Verdict & Scoring Engine                 │
        │          🟢 VERIFIED  │  🟡 SUSPICIOUS  │  🚨 FAKE FRAUD       │
        └───────────────────────────────┬───────────────────────────────┘
                                        │
                         [ Diagnostic Report & Guidance ]
```

---

## 🚀 3. Key Features

| Feature | Description |
| :--- | :--- |
| **🔍 Multi-App OCR Extraction** | Extracts Amount, Payee Name, Payee VPA, 12-digit UTR, Status, and Date from Google Pay, PhonePe, Paytm, BHIM, etc. |
| **⚖️ 15+ Forensic Rule Checks** | Tests UTR digit length, dummy patterns (`123456789012`), unverified PSP handles, EXIF editor metadata, and NPCI amount limits. |
| **🤖 Scikit-Learn ML Model** | 12-feature Random Forest ensemble predicting fraud probability with confidence scores. |
| **📷 Reverse QR Scam Detector** | Analyzes `upi://pay` payloads and alerts users if a scammer is attempting an unauthorized debit disguised as a refund/advance. |
| **🔎 Cybercrime Threat Directory** | Search any UPI ID or phone number against community and national blacklist reports. |
| **🚨 Live Community Feed** | Crowd-sourced fraud intelligence feed with instant incident reporting. |
| **🎯 Scam Simulator Quiz** | Interactive "Spot the Fake" cybersecurity educational game for viva and student awareness. |
| **📊 Admin Intelligence Dashboard** | Chart.js interactive visualizations for app distribution, fraud types, and blacklist management. |
| **🌓 Dark & Light Themes** | Responsive cyber glassmorphism design system. |

---

## 🛠️ 4. Technology Stack

- **Backend Framework**: Python FastAPI + Uvicorn
- **Database & ORM**: SQLite / SQLAlchemy (zero-config local DB, easily migratable to MySQL/PostgreSQL)
- **OCR & Image Processing**: Pillow (PIL), PyTesseract, EXIF Metadata Inspector
- **Machine Learning**: Scikit-Learn (`RandomForestClassifier`), NumPy, SciPy
- **Frontend**: Vanilla HTML5, CSS3 Glassmorphism Design System, Modern JavaScript (ES6+ SPA)
- **Data Visualizations**: Chart.js

---

## 🗄️ 5. Database Schema

The SQLite database (`data/upi_scam.db`) includes 8 structured tables:
1. `users`: Authentication, full name, role (`user` / `admin`), and status.
2. `uploaded_screenshots`: Uploaded image paths, file hash (SHA-256 for duplicate detection), EXIF software metadata.
3. `ocr_results`: Raw extracted text, parsed amount, receiver VPA, UTR number, detected app.
4. `fraud_analyses`: Calculated risk score (0-100), risk level (`VERIFIED`, `SUSPICIOUS`, `FAKE_FRAUD`), triggered rules JSON, ML probability.
5. `transactions`: Transaction ledger with reference numbers and flagging status.
6. `fraud_reports`: User-submitted fraud cases with description, reported phone, and amount.
7. `blacklist_vpas`: Database of known phishing handles, categories, severity, and report counters.
8. `notifications` & `audit_logs`: Activity tracking and security logging.

---

## 💻 6. Quick Setup & Running in VS Code

### Step 1: Open the Project Directory
Open VS Code in the project folder:
```bash
cd "c:\Users\DHARNASH\OneDrive\Desktop\PROJECT IDEAS\upi scam"
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the 1-Click Server
```bash
python run.py
```
*The web interface will automatically open at **`http://127.0.0.1:8000`**.*

### 👤 Default Demo Credentials:
- **Admin Portal**: `admin` / `admin123`
- **Merchant Demo**: `demo_user` / `demo123`

---

## 🧪 7. Running Unit Tests

To run the automated forensic test suite:
```bash
python -m unittest tests/test_engine.py
```

---

## 🎓 8. College CSE Project Viva & Presentation Q&A

### Q1: Why is a payment screenshot alone never proof of payment?
**Answer**: Screenshots are client-side visual representations that can be fabricated in seconds using spoofing applications (FakePay) or image editors (Photoshop, Canva). In financial systems, fund settlement occurs on the NPCI banking switch. A merchant must always confirm credit in their bank statement or soundbox before releasing goods.

### Q2: What is the NPCI standard for UPI UTR / RRN numbers?
**Answer**: National Payments Corporation of India (NPCI) mandates that all UPI transactions have a strictly **12-digit numeric Unique Transaction Reference (UTR)**. Fake payment apps frequently generate 8-digit or 10-digit random IDs or trivial dummy patterns (`123456789012`), which our forensic engine flags immediately.

### Q3: What is the "Reverse QR Scam" and how does the system detect it?
**Answer**: Scammers trick victims (especially sellers on marketplace platforms like OLX) by sending a payment QR code and claiming *"Scan this QR code to receive advance payment"*. In UPI architecture, scanning a `upi://pay` QR code ALWAYS debits money. Our QR analyzer inspects the URI payload, extracts the payee parameters, and raises a critical alert explaining that entering a UPI PIN will deduct money.

### Q4: How do the Rule Engine and Machine Learning model collaborate?
**Answer**: The system uses a hybrid defense approach:
1. The **Rule Engine** evaluates deterministic banking rules (UTR length, checksums, blacklists, registered PSP handles).
2. The **Random Forest Classifier** evaluates a 12-dimensional feature vector (entropy, log amount, prior rule severity, EXIF tags) to capture subtle non-linear fraud patterns.
3. The final risk score and verdict combine both evaluations.

---

## 🔒 Security Compliance
- **No Sensitive Authentication Data**: The application strictly never requests, processes, or stores UPI PINs, bank account passwords, or OTPs.
- **Privacy First**: Uploaded screenshot hashes prevent duplicate spamming while safeguarding data integrity.

---
*Created for Academic Excellence & Practical Cyber Fraud Defense.*
