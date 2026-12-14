import re
from urllib.parse import urlparse, parse_qs
from typing import Dict, Any, List
from backend.app.engine.upi_validator import UPIValidator

class QRAnalyzer:
    """
    UPI QR Code and Payment URI Security Analyzer.
    Detects Reverse-QR scams, Phishing VPAs, and unauthorized debit intents.
    """

    @classmethod
    def parse_upi_uri(cls, uri_string: str) -> Dict[str, Any]:
        """
        Parses a standard UPI payment URI (e.g. upi://pay?pa=...&pn=...&am=...&cu=INR)
        """
        if not uri_string:
            return {"is_upi": False, "error": "Empty QR payload"}

        uri_string = uri_string.strip()
        is_upi_scheme = uri_string.startswith("upi://pay") or uri_string.startswith("upi://")

        # Parse query params
        params = {}
        if "?" in uri_string:
            query_str = uri_string.split("?", 1)[1]
            parsed_qs = parse_qs(query_str)
            for k, v in parsed_qs.items():
                params[k.lower()] = v[0] if v else ""

        # If it's just a raw UPI ID
        if not is_upi_scheme and "@" in uri_string and " " not in uri_string:
            params["pa"] = uri_string
            is_upi_scheme = True

        return {
            "is_upi": is_upi_scheme,
            "raw_uri": uri_string,
            "payee_vpa": params.get("pa", ""),
            "payee_name": params.get("pn", ""),
            "amount": float(params.get("am", 0.0)) if params.get("am") and params.get("am").replace(".", "", 1).isdigit() else None,
            "currency": params.get("cu", "INR"),
            "transaction_note": params.get("tn", ""),
            "merchant_code": params.get("mc", ""),
            "params": params
        }

    @classmethod
    def analyze_qr_security(cls, uri_string: str) -> Dict[str, Any]:
        """
        Evaluates security risks, Reverse QR scam indicators, and VPA legitimacy.
        """
        parsed = cls.parse_upi_uri(uri_string)
        if not parsed["is_upi"] and not parsed.get("payee_vpa"):
            return {
                "is_valid_upi_qr": False,
                "is_suspicious": True,
                "risk_level": "SUSPICIOUS",
                "qr_type": "NON_UPI_OR_MALICIOUS_LINK",
                "parsed_params": parsed,
                "warning_messages": ["This QR code does not point to a recognized UPI payment intent. It might be a phishing or web redirection link."],
                "advice": "Do NOT open untrusted web links or scan unverified codes from strangers."
            }

        warnings: List[str] = []
        is_suspicious = False
        risk_level = "SAFE"
        qr_type = "STANDARD_PAYMENT"

        payee_vpa = parsed.get("payee_vpa", "")
        vpa_check = UPIValidator.validate_vpa(payee_vpa)

        # 1. Reverse QR Scam Check
        # If someone tells you scanning this will RECEIVE money:
        warnings.append(
            "⚠️ CRITICAL REMINDER: Scanning any UPI QR code will DEDUCT / DEBIT money from your bank account. You NEVER need to scan a QR code or enter your UPI PIN to RECEIVE money!"
        )

        if not vpa_check["is_valid_format"]:
            is_suspicious = True
            risk_level = "HIGH_RISK"
            warnings.append("The QR code contains an invalid or malformed Payee UPI ID.")

        if vpa_check["is_suspicious_handle"]:
            is_suspicious = True
            risk_level = "DANGEROUS_COLLECT_REQUEST"
            warnings.append(f"Scam Trigger: Payee UPI ID contains suspicious impersonation keywords: {', '.join(vpa_check.get('matched_keywords', []))}")

        if not vpa_check["is_recognized_psp"]:
            warnings.append(f"Payee bank handle '@{vpa_check.get('handle')}' is not recognized among standard NPCI banking handles.")
            if risk_level == "SAFE":
                risk_level = "SUSPICIOUS"

        note = (parsed.get("transaction_note") or "").lower()
        suspicious_notes = ["refund", "cashback", "lottery", "claim prize", "kyc verification", "winner"]
        for sn in suspicious_notes:
            if sn in note:
                is_suspicious = True
                risk_level = "DANGEROUS_COLLECT_REQUEST"
                warnings.append(f"Transaction note contains deceptive text: '{parsed.get('transaction_note')}'. Scammers use this to fool victims into paying.")
                break

        # Check amount
        amount = parsed.get("amount")
        if amount and amount > 50000:
            warnings.append(f"High transaction amount: ₹{amount:,.2f}. Double check payee before authorizing.")

        if is_suspicious or risk_level != "SAFE":
            advice = "DO NOT SCAN or enter your UPI PIN. If an unknown buyer or caller asked you to scan this to get money, it is a 100% CONFIRMED SCAM."
        else:
            advice = "Verify the merchant name and amount on your UPI app screen before entering your secret UPI PIN."

        return {
            "is_valid_upi_qr": True,
            "is_suspicious": is_suspicious,
            "risk_level": risk_level,
            "qr_type": qr_type,
            "parsed_params": {
                "payee_vpa": payee_vpa,
                "payee_name": parsed.get("payee_name") or "Not Specified",
                "amount": amount,
                "currency": parsed.get("currency", "INR"),
                "transaction_note": parsed.get("transaction_note") or "None",
                "is_recognized_bank": vpa_check["is_recognized_psp"]
            },
            "warning_messages": warnings,
            "advice": advice
        }
