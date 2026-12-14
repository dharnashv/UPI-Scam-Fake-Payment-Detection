from typing import Dict, Any, List, Optional
from datetime import datetime
from backend.app.engine.upi_validator import UPIValidator
from backend.app.config import settings

class FraudRuleEngine:
    """
    Multi-factor Rule-Based Fraud Detection Engine for UPI Transactions.
    Evaluates 15+ forensic rules and calculates risk scores (0 to 100).
    """

    @classmethod
    def evaluate_transaction(
        cls,
        extracted_data: Dict[str, Any],
        exif_data: Optional[Dict[str, Any]] = None,
        blacklisted_vpas: Optional[set] = None,
        blacklisted_phones: Optional[set] = None
    ) -> Dict[str, Any]:
        
        blacklisted_vpas = blacklisted_vpas or set()
        blacklisted_phones = blacklisted_phones or set()
        exif_data = exif_data or {}

        rules_triggered: List[Dict[str, str]] = []
        risk_score: float = 0.0

        # Sub-scores breakdown
        factor_scores = {
            "utr_score": 0.0,
            "vpa_score": 0.0,
            "app_signature_score": 0.0,
            "timestamp_score": 0.0,
            "amount_score": 0.0,
            "visual_layout_score": 0.0,
            "blacklist_score": 0.0
        }

        # ----------------------------------------------------
        # Rule 1: UTR / Reference Number Check
        # ----------------------------------------------------
        utr = extracted_data.get("utr_number")
        utr_check = UPIValidator.validate_utr(utr or "")
        
        if not utr:
            rules_triggered.append({
                "code": "RULE_MISSING_UTR",
                "severity": "HIGH",
                "title": "Missing Transaction Reference (UTR)",
                "description": "Standard UPI payment proofs always display a 12-digit UPI Ref/UTR number. Its absence is a strong indicator of spoofing."
            })
            factor_scores["utr_score"] += 35.0
        elif not utr_check["is_numeric_12"]:
            rules_triggered.append({
                "code": "RULE_INVALID_UTR_FORMAT",
                "severity": "CRITICAL",
                "title": f"Invalid UTR Length ({len(utr_check.get('cleaned_utr', ''))} digits)",
                "description": "Official NPCI UPI transaction reference numbers are strictly 12 numerical digits. Fake payment apps frequently generate 8 or 10-digit IDs."
            })
            factor_scores["utr_score"] += 45.0
        elif utr_check["has_suspicious_pattern"]:
            rules_triggered.append({
                "code": "RULE_DUMMY_UTR_PATTERN",
                "severity": "CRITICAL",
                "title": "Known Dummy / Spoof UTR Sequence Detected",
                "description": f"The UTR '{utr}' matches known sequences produced by FakePay or spoof APK generators."
            })
            factor_scores["utr_score"] += 50.0
        else:
            # Valid UTR bonus (reduces risk slightly)
            factor_scores["utr_score"] = max(0.0, factor_scores["utr_score"] - 5.0)

        # ----------------------------------------------------
        # Rule 2: Receiver VPA (UPI ID) Analysis
        # ----------------------------------------------------
        receiver_vpa = extracted_data.get("receiver_vpa")
        if receiver_vpa:
            vpa_check = UPIValidator.validate_vpa(receiver_vpa)
            
            if not vpa_check["is_valid_format"]:
                rules_triggered.append({
                    "code": "RULE_MALFORMED_VPA",
                    "severity": "HIGH",
                    "title": "Malformed UPI ID Syntax",
                    "description": f"The UPI ID '{receiver_vpa}' does not follow standard username@bank format."
                })
                factor_scores["vpa_score"] += 30.0

            if vpa_check["is_suspicious_handle"]:
                rules_triggered.append({
                    "code": "RULE_PHISHING_VPA_KEYWORDS",
                    "severity": "CRITICAL",
                    "title": "Impersonation / Phishing Keywords in UPI ID",
                    "description": f"UPI ID contains keywords: {', '.join(vpa_check.get('matched_keywords', []))}. Often used in fake customer support and refund scams."
                })
                factor_scores["vpa_score"] += 45.0

            if not vpa_check["is_recognized_psp"]:
                rules_triggered.append({
                    "code": "RULE_UNKNOWN_PSP_HANDLE",
                    "severity": "MEDIUM",
                    "title": f"Unverified Bank Handle (@{vpa_check.get('handle')})",
                    "description": "The handle is not part of NPCI's standard banking handles whitelist."
                })
                factor_scores["vpa_score"] += 15.0

            # Blacklist check
            if receiver_vpa.lower() in {v.lower() for v in blacklisted_vpas}:
                rules_triggered.append({
                    "code": "RULE_BLACKLISTED_VPA_MATCH",
                    "severity": "CRITICAL",
                    "title": "Known Fraudulent UPI ID in Database Blacklist",
                    "description": f"The UPI ID '{receiver_vpa}' has been previously reported and confirmed as fraudulent by users/admins."
                })
                factor_scores["blacklist_score"] += 60.0
        else:
            rules_triggered.append({
                "code": "RULE_NO_VPA_EXTRACTED",
                "severity": "MEDIUM",
                "title": "No Clear UPI ID Detected",
                "description": "The payment proof does not show a clear payee UPI identifier."
            })
            factor_scores["vpa_score"] += 15.0

        # ----------------------------------------------------
        # Rule 3: Payment Status Check
        # ----------------------------------------------------
        status = (extracted_data.get("payment_status") or "").upper()
        if status == "COLLECT_REQUEST":
            rules_triggered.append({
                "code": "RULE_COLLECT_REQUEST_DECEPTION",
                "severity": "CRITICAL",
                "title": "Deceptive 'Collect Request' Screen",
                "description": "This screenshot displays a payment request or debit authorization rather than an incoming completed transfer."
            })
            factor_scores["visual_layout_score"] += 50.0
        elif status in ["PROCESSING", "PENDING"]:
            rules_triggered.append({
                "code": "RULE_PENDING_PAYMENT_STATUS",
                "severity": "HIGH",
                "title": "Payment is Still in Processing/Pending State",
                "description": "The funds have not settled. Money might be rolled back or fail completely."
            })
            factor_scores["visual_layout_score"] += 25.0
        elif status == "FAILED":
            rules_triggered.append({
                "code": "RULE_FAILED_TRANSACTION",
                "severity": "CRITICAL",
                "title": "Failed Transaction Presented as Proof",
                "description": "The transaction explicitly indicates a failure state."
            })
            factor_scores["visual_layout_score"] += 60.0

        # ----------------------------------------------------
        # Rule 4: Amount Plausibility Check
        # ----------------------------------------------------
        amount = extracted_data.get("amount")
        if amount is not None:
            if amount <= 0:
                rules_triggered.append({
                    "code": "RULE_ZERO_AMOUNT",
                    "severity": "CRITICAL",
                    "title": "Invalid ₹0 Transaction Amount",
                    "description": "Legitimate UPI payment proofs contain a positive transferred amount."
                })
                factor_scores["amount_score"] += 40.0
            elif amount > 100000: # Standard NPCI per-transaction limit for normal P2P
                rules_triggered.append({
                    "code": "RULE_EXCEEDS_NPCI_LIMIT",
                    "severity": "HIGH",
                    "title": f"Amount (₹{amount:,.2f}) Exceeds Standard UPI P2P Cap (₹1,00,000)",
                    "description": "NPCI sets standard UPI peer-to-peer limits at ₹1,00,000 per transaction. Scammers often fabricate huge screenshots (₹2,50,000+) to claim accidental transfers."
                })
                factor_scores["amount_score"] += 30.0
        else:
            rules_triggered.append({
                "code": "RULE_MISSING_AMOUNT",
                "severity": "MEDIUM",
                "title": "Transaction Amount Could Not Be Read",
                "description": "Could not identify the exact numerical payment figure from the image."
            })
            factor_scores["amount_score"] += 15.0

        # ----------------------------------------------------
        # Rule 5: EXIF / Metadata Tamper Detection
        # ----------------------------------------------------
        if exif_data.get("is_suspicious_editor"):
            rules_triggered.append({
                "code": "RULE_IMAGE_EDITOR_DETECTED",
                "severity": "CRITICAL",
                "title": f"Image Created/Modified with {exif_data.get('editor_name', 'Photo Editor')}",
                "description": "EXIF metadata proves this image was processed with image editing software, suggesting forged text or numbers."
            })
            factor_scores["visual_layout_score"] += 45.0

        # ----------------------------------------------------
        # Rule 6: App Branding Consistency
        # ----------------------------------------------------
        raw_text = (extracted_data.get("raw_text") or "").lower()
        spoof_keywords = ["fakepay", "spoof", "prank", "fake payment", "generator", "demo transfer"]
        for sk in spoof_keywords:
            if sk in raw_text:
                rules_triggered.append({
                    "code": "RULE_SPOOF_WATERMARK_DETECTED",
                    "severity": "CRITICAL",
                    "title": "Prank / Spoof App Watermark Found",
                    "description": f"The screenshot text contains spoof generator signature: '{sk}'."
                })
                factor_scores["app_signature_score"] += 60.0
                break

        # Calculate Total Risk Score (clamped between 0 and 100)
        raw_sum = sum(factor_scores.values())
        risk_score = min(100.0, max(0.0, raw_sum))

        # Determine Verdict & Risk Level
        if risk_score >= 60.0 or any(r["severity"] == "CRITICAL" for r in rules_triggered):
            risk_level = "FAKE_FRAUD"
            is_fake = True
            verdict_title = "🚨 Possible Fake / High-Risk Payment"
            verdict_summary = "Multiple critical anomalies detected. This screenshot shows strong evidence of being forged, spoofed, or non-settled."
        elif risk_score >= 30.0:
            risk_level = "SUSPICIOUS"
            is_fake = False
            verdict_title = "⚠️ Suspicious Transaction Proof"
            verdict_summary = "Certain parameters could not be verified or contain inconsistencies. Do NOT deliver goods until bank balance is confirmed."
        else:
            risk_level = "VERIFIED"
            is_fake = False
            verdict_title = "✅ Parameters Formally Valid"
            verdict_summary = "Transaction identifiers conform to standard banking formats. However, always verify actual credit in your bank app!"

        # Tailored Safety Guidelines
        safety_guidelines = [
            "⚠️ Rule of Thumb: A screenshot alone is NEVER guarantee of funds! Scammers easily fake them.",
            "1. Open your official Bank / UPI application directly (e.g. GPay, PhonePe, Paytm, YONO).",
            "2. Check your 'Bank Balance' or 'Transaction History' inside the official banking app.",
            "3. Look for the exact SMS sent directly from your bank's 6-character sender ID (e.g., VK-HDFCBK, JM-SBIINB).",
            "4. Never enter your UPI PIN to 'receive' or 'refund' money to an unknown party."
        ]

        if is_fake:
            safety_guidelines.insert(0, "🚨 DO NOT RELEASE ANY GOODS, SERVICES, OR CASH! The provided proof is highly likely forged.")

        return {
            "risk_score": round(risk_score, 1),
            "risk_level": risk_level,
            "is_fake": is_fake,
            "verdict_title": verdict_title,
            "verdict_summary": verdict_summary,
            "rules_triggered": rules_triggered,
            "risk_factors": factor_scores,
            "safety_guidelines": safety_guidelines
        }
