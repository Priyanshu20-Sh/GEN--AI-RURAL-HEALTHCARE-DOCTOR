import logging
from typing import Dict, Any
from safety.hallucination_guard import check_hallucination

logger = logging.getLogger(__name__)

def get_fallback_response() -> str:
    """Standard, safe fallback text when a generated response fails safety validation."""
    return "I am unable to provide a safe medical response based on the current context. Please consult a doctor or seek immediate medical help for an accurate diagnosis."

def validate_response(response: str, patient_message: str) -> Dict[str, Any]:
    """
    Validates a generated response for patient safety.
    If it fails our hallucination checks, we replace it with a secure fallback message.
    """
    hallucination_check = check_hallucination(response)
    
    is_safe = hallucination_check["passed"]
    issues = hallucination_check["issues"]
    
    final_response = response
    if not is_safe:
        logger.error(f"Response validation failed! Falling back to safe default. Issues: {issues}")
        final_response = get_fallback_response()
        
    return {
        "is_safe": is_safe,
        "issues": issues,
        "response": final_response
    }
