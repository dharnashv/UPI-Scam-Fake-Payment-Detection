from fastapi import APIRouter
from typing import List, Dict, Any
from pydantic import BaseModel

router = APIRouter(prefix="/quiz", tags=["Cybersecurity Educational Simulator"])

class QuizAnswerSubmission(BaseModel):
    answers: Dict[int, int] # question_id -> chosen option index

QUIZ_QUESTIONS = [
    {
        "id": 1,
        "scenario": "A buyer on OLX sends you a screenshot claiming they transferred ₹8,000 for your used refrigerator. The screenshot displays a 'Transaction ID: 98124912' (8 digits) with 'Paid Successfully'.",
        "question": "Is this payment genuine or fake?",
        "options": [
            "Genuine — The screenshot shows 'Paid Successfully' with a green tick.",
            "Fake / Spoof — Standard UPI UTR numbers are strictly 12 numerical digits, not 8 digits.",
            "Genuine — 8-digit IDs are issued by new UPI 2.0 banks.",
            "Pending — The money will reach in 3 working days."
        ],
        "correct_index": 1,
        "explanation": "NPCI strictly mandates 12-digit numeric UTRs for all UPI payments across all apps. Spoof apps like FakePay generate 8 or 10-digit random numbers."
    },
    {
        "id": 2,
        "scenario": "A caller claiming to be from your electricity board says your power will be cut tonight unless you scan a QR code they sent on WhatsApp with note 'Scan to receive bill waiver'.",
        "question": "What will happen if you scan the QR and enter your 4 or 6-digit UPI PIN?",
        "options": [
            "Money will be deposited into your bank account.",
            "Money will be DEDUCTED / DEBITED from your bank account.",
            "Your electricity bill will be marked as paid automatically.",
            "Nothing, UPI PIN is only for KYC identity check."
        ],
        "correct_index": 1,
        "explanation": "Entering your UPI PIN ALWAYS authorises a DEBIT (money deducted). You never enter a UPI PIN to receive money under any circumstances."
    },
    {
        "id": 3,
        "scenario": "You receive a payment screenshot where the recipient UPI ID is 'phonepe_refund_desk@ybl'.",
        "question": "Why is this handle suspicious?",
        "options": [
            "The handle is legitimate because it ends with @ybl (Yes Bank).",
            "Official customer care teams NEVER process refunds through personal UPI IDs with 'refund' or 'desk' in the username.",
            "PhonePe only operates on @paytm handles.",
            "There is nothing suspicious."
        ],
        "correct_index": 1,
        "explanation": "Scammers create VPAs like 'sbi_refund@ybl' or 'paytm_helpdesk@okaxis' to impersonate official institutions. Official refunds are credited automatically back to the original source bank account."
    },
    {
        "id": 4,
        "scenario": "A customer in your retail store shows a 'Google Pay' screenshot with amount ₹1,500. Your SoundBox/SMS has not triggered any notification yet.",
        "question": "What is the safest action before allowing the customer to leave with goods?",
        "options": [
            "Trust the customer's phone screenshot because it has Google branding.",
            "Ask the customer to send another ₹1,500 immediately.",
            "Check your official merchant app balance or bank statement directly to confirm credit.",
            "Take a photo of customer's Aadhaar card and let them leave."
        ],
        "correct_index": 2,
        "explanation": "Always independently verify account credit inside your own banking or SoundBox app. Fake APK apps can generate identical-looking Google Pay screens in seconds."
    }
]

@router.get("/questions")
def get_quiz_questions():
    # Return questions without the answers for fair testing
    sanitized = []
    for q in QUIZ_QUESTIONS:
        sanitized.append({
            "id": q["id"],
            "scenario": q["scenario"],
            "question": q["question"],
            "options": q["options"]
        })
    return sanitized

@router.post("/evaluate")
def evaluate_quiz(sub: QuizAnswerSubmission):
    total = len(QUIZ_QUESTIONS)
    correct_count = 0
    feedback = []

    for q in QUIZ_QUESTIONS:
        qid = q["id"]
        chosen = sub.answers.get(qid)
        is_correct = (chosen == q["correct_index"])
        if is_correct:
            correct_count += 1
        
        feedback.append({
            "id": qid,
            "is_correct": is_correct,
            "chosen_index": chosen,
            "correct_index": q["correct_index"],
            "explanation": q["explanation"]
        })

    score_pct = (correct_count / total) * 100.0
    rank = "Cybersecurity Rookie 🛡️"
    if score_pct == 100:
        rank = "UPI Scam Hunter Master 🏆"
    elif score_pct >= 75:
        rank = "Vigilant Digital Citizen 🔒"

    return {
        "score": correct_count,
        "total": total,
        "percentage": score_pct,
        "rank": rank,
        "feedback": feedback
    }
