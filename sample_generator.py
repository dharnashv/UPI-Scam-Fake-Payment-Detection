import os
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from backend.app.config import SAMPLES_DIR

def generate_sample_images():
    """
    Generates realistic demo screenshots for testing and presentations:
    1. sample_genuine_gpay.png (Verified genuine payment)
    2. sample_fake_paytm_spoof.png (FakePay spoof generator with invalid 8-digit UTR)
    3. sample_phonepe_phishing.png (Fake refund support UPI ID)
    4. sample_reverse_qr_scam.png (Collect request disguise)
    """
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Genuine Google Pay
    img1 = Image.new("RGB", (420, 680), color="#1A73E8")
    d1 = ImageDraw.Draw(img1)
    
    # White card container
    d1.rectangle([(20, 70), (400, 630)], fill="#FFFFFF", outline="#E0E0E0", width=2)
    # Checkmark circle
    d1.ellipse([(180, 100), (240, 160)], fill="#1E8E3E")
    d1.text((202, 115), "✓", fill="#FFFFFF")
    
    d1.text((155, 180), "Paid to", fill="#5F6368")
    d1.text((130, 205), "Amit Sharma", fill="#202124")
    d1.text((125, 230), "amit.sharma@okhdfcbank", fill="#70757A")
    d1.text((120, 280), "₹ 2,500.00", fill="#1A73E8")
    
    d1.line([(40, 360), (380, 360)], fill="#F1F3F4", width=2)
    d1.text((45, 380), "UPI transaction ID", fill="#5F6368")
    d1.text((45, 405), "409218390192", fill="#202124") # Valid 12 digit
    
    d1.text((45, 450), "To: Amit Sharma", fill="#5F6368")
    d1.text((45, 475), "amit.sharma@okhdfcbank", fill="#202124")
    
    d1.text((45, 520), "Google Pay • Completed", fill="#1E8E3E")
    d1.text((45, 545), "02 Oct 2026, 11:20 AM", fill="#70757A")
    
    img1.save(SAMPLES_DIR / "sample_genuine_gpay.png")

    # 2. Fake Paytm Spoof (Invalid 8-digit UTR & Spoof app marker)
    img2 = Image.new("RGB", (420, 680), color="#002E6E")
    d2 = ImageDraw.Draw(img2)
    
    d2.rectangle([(20, 70), (400, 630)], fill="#FFFFFF")
    d2.ellipse([(180, 100), (240, 160)], fill="#00BAF2")
    d2.text((202, 115), "✓", fill="#FFFFFF")
    
    d2.text((125, 180), "Payment Successful", fill="#00BAF2")
    d2.text((115, 220), "₹ 15,000", fill="#002E6E")
    d2.text((140, 270), "To: Rajesh Mobile Shop", fill="#333333")
    
    d2.line([(40, 340), (380, 340)], fill="#E5E5E5", width=2)
    d2.text((45, 370), "Paytm Ref ID:", fill="#666666")
    d2.text((45, 395), "98124912", fill="#111111") # INVALID: only 8 digits!
    
    d2.text((45, 440), "UPI ID: 9876543210@paytm", fill="#666666")
    d2.text((45, 490), "Date: 02 Oct 2026, 11:25 AM", fill="#666666")
    d2.text((120, 580), "Created with FakePay Demo", fill="#CCCCCC") # Spoof signature!
    
    img2.save(SAMPLES_DIR / "sample_fake_paytm_spoof.png")

    # 3. Phishing PhonePe Scam (Suspicious handle keywords)
    img3 = Image.new("RGB", (420, 680), color="#5F259F")
    d3 = ImageDraw.Draw(img3)
    
    d3.rectangle([(20, 70), (400, 630)], fill="#FFFFFF")
    d3.ellipse([(180, 100), (240, 160)], fill="#5F259F")
    d3.text((202, 115), "✓", fill="#FFFFFF")
    
    d3.text((145, 180), "Paid to PhonePe Support", fill="#333333")
    d3.text((125, 210), "sbi_kyc_refund@ybl", fill="#D93025") # Phishing keyword!
    d3.text((130, 260), "₹ 4,999.00", fill="#5F259F")
    
    d3.line([(40, 340), (380, 340)], fill="#E5E5E5", width=2)
    d3.text((45, 370), "Transaction ID:", fill="#666666")
    d3.text((45, 395), "T260930112345", fill="#111111")
    d3.text((45, 440), "UPI Ref No: 123456789012", fill="#D93025") # Dummy sequence!
    d3.text((45, 490), "PhonePe • Transaction Successful", fill="#1E8E3E")
    
    img3.save(SAMPLES_DIR / "sample_phonepe_phishing.png")

    # 4. Reverse QR Scam (Collect request presented as credit)
    img4 = Image.new("RGB", (420, 680), color="#D93025")
    d4 = ImageDraw.Draw(img4)
    
    d4.rectangle([(20, 70), (400, 630)], fill="#FFFFFF")
    d4.text((100, 110), "PAYMENT REQUEST", fill="#D93025")
    d4.text((80, 140), "Scan QR to Receive ₹5,000", fill="#111111")
    
    d4.rectangle([(130, 190), (290, 350)], fill="#EEEEEE", outline="#000000", width=4)
    d4.text((140, 260), "[ UPI QR CODE ]", fill="#000000")
    
    d4.text((45, 380), "Payee: lotteryprize@upi", fill="#D93025")
    d4.text((45, 415), "Amount: ₹ 5,000.00", fill="#111111")
    d4.text((45, 450), "Note: Enter UPI PIN to approve refund", fill="#D93025") # SCAM TRICK!
    d4.text((45, 520), "Status: Collect Request Initiated", fill="#E37400")
    
    img4.save(SAMPLES_DIR / "sample_reverse_qr_scam.png")

if __name__ == "__main__":
    generate_sample_images()
