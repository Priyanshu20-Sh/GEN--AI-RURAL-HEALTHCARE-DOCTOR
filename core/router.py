import logging
from safety.emergency_rules import check_for_emergency

logger = logging.getLogger(__name__)

def route(user_message: str, current_stage: str) -> str:
    """
    Decides which agent should handle the patient's message next.
    If there is any emergency word in the message, it immediately overrides
    and routes to the emergency agent.
    """
    try:
        # 1. Check for immediate emergency flags first
        emergency_check = check_for_emergency(user_message)
        if emergency_check["is_emergency"]:
            return "emergency"
            
        # 2. Follow the standard step-by-step patient flow
        if current_stage == "intake":
            return "intake"
        elif current_stage == "triage":
            return "triage"
        elif current_stage == "diagnosis":
            return "diagnosis"
        elif current_stage == "report":
            return "report"
            
        return "done"
    except Exception as e:
        logger.error(f"Error in router logic: {e}")
        return "done"
