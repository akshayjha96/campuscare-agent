from typing import List, Dict

def route_ticket(
    original_text: str,
    redacted_text: str,
    category: str,
    urgency: str,
    prompt_injection_detected: bool
) -> Dict[str, any]:
    risk_flags = []
    
    # 1. Prompt Injection
    if prompt_injection_detected:
        risk_flags.append("Prompt Injection Blocked")
        return {
            "status": "escalated",
            "risk_flags": risk_flags
        }
        
    # 2. Safety Concern or Urgent Urgency
    if category == "safety" or urgency == "urgent":
        risk_flags.append("Safety/Urgency Escalation")
        return {
            "status": "pending",
            "risk_flags": risk_flags
        }
        
    # 3. Finance/Documents ticket containing PII (detected by checking if original text has been modified by redaction)
    pii_detected = (original_text != redacted_text)
    if category in ["finance", "documents"] and pii_detected:
        risk_flags.append("Sensitive PII in Financial/Document Request")
        return {
            "status": "pending",
            "risk_flags": risk_flags
        }
        
    # 4. Low-risk ticket (academic, IT, general, or finance/docs with NO PII)
    # Status is set to "pending_approval" to show that a draft response is ready for human review.
    return {
        "status": "pending_approval",
        "risk_flags": []
    }
