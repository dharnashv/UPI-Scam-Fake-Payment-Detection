import sys
import webbrowser
import threading
import time

def print_banner():
    print("=" * 70)
    print(" 🛡️  UPI SCAM & FAKE PAYMENT DETECTION SYSTEM")
    print(" 🚀  AI-Powered Cyber Defense & OCR Transaction Verification")
    print("=" * 70)
    print(" • Backend Server:  http://127.0.0.1:8000")
    print(" • Web App & UI:    http://127.0.0.1:8000")
    print(" • API Docs:        http://127.0.0.1:8000/docs")
    print("-" * 70)
    print(" 👤 Demo Logins:")
    print("   - Admin:    admin      / admin123")
    print("   - Merchant: demo_user  / demo123")
    print("=" * 70)

def open_browser():
    time.sleep(1.5)
    try:
        webbrowser.open("http://127.0.0.1:8000")
    except Exception:
        pass

if __name__ == "__main__":
    print_banner()
    threading.Thread(target=open_browser, daemon=True).start()
    
    import uvicorn
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
