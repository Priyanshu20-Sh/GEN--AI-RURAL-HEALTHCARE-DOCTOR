from .constants import LOW, MEDIUM, HIGH, CRITICAL

# Risk scores out of 10
SYMPTOM_RISK_SCORES = {
    "mild fever": 2,
    "cough": 2,
    "headache": 3,
    "body ache": 3,
    "stomach ache": 4,
    "vomiting": 5,
    "diarrhea": 5,
    "high fever": 6,
    "dizziness": 6,
    "blurred vision": 7,
    "shortness of breath": 8,
    "chest pain": 10,
    "heavy bleeding": 10,
    "unconscious": 10,
    "seizure": 10
}

EMERGENCY_THRESHOLD = 8

def get_severity(score: int) -> str:
    """Determine the severity level based on a numeric risk score."""
    if score >= EMERGENCY_THRESHOLD:
        return CRITICAL
    elif score >= 6:
        return HIGH
    elif score >= 4:
        return MEDIUM
    return LOW
