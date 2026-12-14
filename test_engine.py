import unittest
from backend.app.engine.upi_validator import UPIValidator
from backend.app.engine.rule_engine import FraudRuleEngine
from backend.app.engine.qr_analyzer import QRAnalyzer
from backend.app.engine.ml_engine import MLFraudClassifier

class TestUPIScamEngine(unittest.TestCase):

    def test_valid_utr(self):
        res = UPIValidator.validate_utr("409218390192")
        self.assertTrue(res["is_valid_utr"])
        self.assertTrue(res["is_numeric_12"])
        self.assertFalse(res["has_suspicious_pattern"])

    def test_invalid_length_utr(self):
        # 8-digit spoof ID
        res = UPIValidator.validate_utr("98124912")
        self.assertFalse(res["is_valid_utr"])
        self.assertFalse(res["is_numeric_12"])

    def test_repeating_dummy_utr(self):
        # Spoof app pattern
        res = UPIValidator.validate_utr("123456789012")
        self.assertFalse(res["is_valid_utr"])
        self.assertTrue(res["has_suspicious_pattern"])

    def test_vpa_validation(self):
        # Legitimate VPA
        res_legit = UPIValidator.validate_vpa("amit.store@okhdfcbank")
        self.assertTrue(res_legit["is_valid_format"])
        self.assertTrue(res_legit["is_recognized_psp"])
        self.assertFalse(res_legit["is_suspicious_handle"])

        # Phishing VPA
        res_phish = UPIValidator.validate_vpa("sbi_kyc_refund@ybl")
        self.assertTrue(res_phish["is_valid_format"])
        self.assertTrue(res_phish["is_suspicious_handle"])

    def test_fraud_rule_engine(self):
        # Fake transaction data
        fake_data = {
            "amount": 15000.0,
            "receiver_vpa": "sbi_kyc_refund@ybl",
            "receiver_name": "SBI Support",
            "utr_number": "123456789012",
            "app_detected": "PhonePe",
            "payment_status": "SUCCESS"
        }
        res = FraudRuleEngine.evaluate_transaction(fake_data)
        self.assertEqual(res["risk_level"], "FAKE_FRAUD")
        self.assertTrue(res["is_fake"])
        self.assertGreaterEqual(res["risk_score"], 60.0)

    def test_qr_analyzer_reverse_scam(self):
        qr_uri = "upi://pay?pa=sbi_refund@upi&pn=Support&am=5000&cu=INR&tn=Refund%20Claim"
        res = QRAnalyzer.analyze_qr_security(qr_uri)
        self.assertTrue(res["is_suspicious"])
        self.assertEqual(res["risk_level"], "DANGEROUS_COLLECT_REQUEST")

    def test_ml_classifier(self):
        extracted = {
            "amount": 2500.0,
            "receiver_vpa": "amit@okhdfcbank",
            "utr_number": "409218390192",
            "payment_status": "SUCCESS"
        }
        rules = {"risk_score": 5.0, "risk_factors": {}}
        ml_res = MLFraudClassifier.predict_fraud_probability(extracted, {}, rules)
        self.assertIn("ml_fraud_probability", ml_res)
        self.assertIn("confidence", ml_res)

if __name__ == "__main__":
    unittest.main()
