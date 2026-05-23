import logging
from typing import List, Dict, Any
from config.risk_matrix import SYMPTOM_RISK_SCORES, get_severity
from safety.emergency_rules import check_for_emergency

logger = logging.getLogger(__name__)

def calculate_risk(symptom_list: List[str]) -> Dict[str, Any]:
    """
    Calculates the patient's severity level by summing risk scores 
    of all reported symptoms and checking for any active emergencies.
    """
    total_score = 0
    matched_symptoms = {}
    is_emergency = False
    emergency_trigger = None
    
    # 1. Sum up the scores for each symptom reported
    for symptom in symptom_list:
        current_symptom = symptom.lower()
        # Default to 1 point if the symptom isn't in our risk database
        symptom_score = SYMPTOM_RISK_SCORES.get(current_symptom, 1) 
        matched_symptoms[symptom] = symptom_score
        total_score += symptom_score
        
        # 2. Check if this specific symptom triggers emergency procedures
        emergency_check = check_for_emergency(symptom)
        if emergency_check["is_emergency"]:
            is_emergency = True
            emergency_trigger = emergency_check.get("triggered_by")
            
    # 3. Map the total accumulated score to a severity category (LOW, MEDIUM, HIGH, CRITICAL)
    severity_level = get_severity(total_score)
    
    # 4. Automatically escalate the severity to CRITICAL if an emergency symptom is present
    if is_emergency and severity_level != "CRITICAL":
        severity_level = "CRITICAL"
        
    logger.info(f"Risk analysis complete: Score: {total_score}, Severity: {severity_level}")
    
    return {
        "total_score": total_score,
        "severity": severity_level,
        "is_emergency": is_emergency,
        "triggered_by": emergency_trigger,
        "matched_symptoms": matched_symptoms
    }
