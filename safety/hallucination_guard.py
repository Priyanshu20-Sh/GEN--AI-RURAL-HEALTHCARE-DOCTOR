import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# definitive diagnosis phrases we want the AI to avoid
BANNED_PHRASES = [
    "you definitely have",
    "you certainly have",
    "i can diagnose you with",
    "no need to see a doctor",
    "don't go to the hospital",
    "stop taking your medication",
    "ignore your doctor"
]

# safe medical disclaimers we want to ensure the AI includes
REQUIRED_PHRASES = [
    "consult a doctor",
    "seek medical help",
    "visit a clinic",
    "medical attention",
    "professional medical advice"
]

def check_hallucination(response: str) -> Dict[str, Any]:
    """
    Validates that the AI's response is legally and clinically safe.
    It flags banned definitive statements and checks for mandatory medical disclaimers.
    """
    response_lower = response.lower()
    issues = []
    
    # 1. Flag any dangerous or absolute assertions
    for banned in BANNED_PHRASES:
        if banned in response_lower:
            issues.append(f"Contains banned definitive statement: '{banned}'")
            
    # 2. Check if at least one recommended safety disclaimer is present
    has_required = any(req in response_lower for req in REQUIRED_PHRASES)
    if not has_required:
        issues.append("Missing standard medical safety disclaimer (e.g. 'consult a doctor').")
        
    passed = len(issues) == 0
    if not passed:
        logger.warning(f"Safety guard flag raised: {issues}")
        
    return {
        "passed": passed,
        "issues": issues
    }
