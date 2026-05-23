import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

# Very simple follow-up logic tracker
followup_count = 0

def ask_followup(current_symptoms: List[str], max_questions: int = 5) -> Optional[str]:
    """Determines if more info is needed, asks a follow-up question."""
    global followup_count
    
    try:
        if followup_count >= max_questions:
            logger.info("Max follow-up questions reached.")
            return None
            
        if not current_symptoms:
            followup_count += 1
            return "Could you please tell me what symptoms you are experiencing?"
            
        # Example naive follow-up
        if "fever" in [s.lower() for s in current_symptoms] and "duration" not in str(current_symptoms):
            followup_count += 1
            return "How many days have you had the fever?"
            
        # If we have basic info, we just proceed
        if len(current_symptoms) >= 2:
            return None
            
        followup_count += 1
        return "Are you experiencing any other symptoms besides what you mentioned?"
    except Exception as e:
        logger.error(f"Error in ask_followup: {e}")
        return None

def reset_followup():
    """Reset follow-up counter for a new session."""
    global followup_count
    followup_count = 0
