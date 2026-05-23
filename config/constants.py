# Severity Levels defined by the user
LOW = "LOW"
MEDIUM = "MEDIUM"
HIGH = "HIGH"
CRITICAL = "CRITICAL"

SEVERITY_LEVELS = {
    LOW: 1,
    MEDIUM: 2,
    HIGH: 3,
    CRITICAL: 4
}

# Critical red flag symptoms that bypass triage
RED_FLAG_SYMPTOMS = [
    "chest pain", 
    "difficulty breathing", 
    "unconscious", 
    "heavy bleeding", 
    "stroke", 
    "heart attack", 
    "seizure", 
    "suicide",
    "severe bleeding",
    "unconsciousness"
]

MAX_FOLLOWUP_QUESTIONS = 5
