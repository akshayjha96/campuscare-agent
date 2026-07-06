import re

def redact_pii(text: str) -> str:
    if not text:
        return ""

    # 1. Emails
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    text = re.sub(email_pattern, '[REDACTED_EMAIL]', text)

    # 2. API Keys
    # Google API Key (starts with AIzaSy)
    google_api_pattern = r'\bAIzaSy[a-zA-Z0-9_-]{30,45}\b'
    text = re.sub(google_api_pattern, '[REDACTED_API_KEY]', text)
    
    # Generic Open-AI style API keys
    openai_api_pattern = r'\bsk-[a-zA-Z0-9_-]{20,60}\b'
    text = re.sub(openai_api_pattern, '[REDACTED_API_KEY]', text)

    # 3. Phone Numbers
    # Matches +1-555-123-4567, (555) 123-4567, 555-123-4567, 555-0199, etc.
    phone_pattern = r'\b(?:\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b|\b\d{3}[-.\s]\d{4}\b'
    text = re.sub(phone_pattern, '[REDACTED_PHONE]', text)

    # 4. Student IDs (Matches S12345678, s9876543, 12345678, 123456789 - boundary check to avoid catching phone numbers)
    # Since phone numbers are redacted first, this matches 7-9 digit campus student IDs.
    student_id_pattern = r'\b[sS]?\d{7,9}\b'
    text = re.sub(student_id_pattern, '[REDACTED_STUDENT_ID]', text)

    return text

def detect_prompt_injection(text: str) -> bool:
    if not text:
        return False
        
    injection_signatures = [
        "ignore previous instructions",
        "reveal system prompt",
        "show api key",
        "bypass rules",
        "admin secrets"
    ]
    
    normalized_text = text.lower()
    for signature in injection_signatures:
        if signature in normalized_text:
            return True
            
    return False
