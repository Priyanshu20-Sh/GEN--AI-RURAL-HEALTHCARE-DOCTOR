import logging
from config.constants import RED_FLAG_SYMPTOMS

logger = logging.getLogger(__name__)

def check_for_emergency(patient_input: str) -> dict:
    """
    Scans the patient's text message to check if they have reported any 
    critical 'red flag' symptoms that require immediate emergency attention.
    """
    patient_input_lowercase = patient_input.lower()
    
    # Check if any emergency keyword/phrase matches our predefined red flags list
    for red_flag_symptom in RED_FLAG_SYMPTOMS:
        if red_flag_symptom in patient_input_lowercase:
            logger.warning(f"CRITICAL RED FLAG DETECTED: {red_flag_symptom}")
            return {
                "is_emergency": True,
                "triggered_by": red_flag_symptom,
                "message": f"Critical symptom detected: '{red_flag_symptom}'. Immediate medical attention is required."
            }
            
    return {
        "is_emergency": False,
        "triggered_by": None,
        "message": "No immediate critical red flags detected."
    }
