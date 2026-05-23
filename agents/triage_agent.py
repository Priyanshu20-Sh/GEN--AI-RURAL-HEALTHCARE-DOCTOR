import logging
from typing import List, Dict, Any
from safety.risk_engine import calculate_risk
from safety.emergency_rules import check_for_emergency
from memory.session_memory import set_severity

logger = logging.getLogger(__name__)

def run_triage(symptom_list: List[str]) -> Dict[str, Any]:
    """
    Evaluates the patient's symptoms, calculates their overall risk level,
    and checks if they require urgent emergency care.
    """
    try:
        # Calculate risk scores based on our predefined symptom matrix
        risk_data = calculate_risk(symptom_list)
        
        # Check if an emergency symptom was triggered
        emergency_trigger = risk_data.get("triggered_by")
        
        # Save the calculated severity level (LOW, MEDIUM, HIGH, CRITICAL) into session memory
        set_severity(risk_data.get("severity", "MEDIUM"))
        
        return {
            "severity": risk_data.get("severity", "MEDIUM"),
            "score": risk_data.get("total_score", 0),
            "is_emergency": risk_data.get("is_emergency", False),
            "triggered_by": emergency_trigger
        }
    except Exception as e:
        logger.error(f"Error in triage agent: {e}")
        return {"error": str(e), "severity": "MEDIUM", "is_emergency": False}
