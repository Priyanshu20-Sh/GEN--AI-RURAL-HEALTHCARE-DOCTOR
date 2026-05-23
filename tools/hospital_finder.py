import logging

logger = logging.getLogger(__name__)

def find_nearest_hospital(village_name: str) -> str:
    """Provides advice on locating nearest healthcare facilities."""
    try:
        logger.info(f"Finding hospital advice for village: {village_name}")
        
        advice = f"""
🏥 **Healthcare Facility Locator for {village_name}**
- Please contact your local ASHA worker immediately for guidance.
- Visit the nearest Primary Health Centre (PHC) in your block.
- For emergencies, dial the National Emergency Number (108 or 104).
"""
        return advice
    except Exception as e:
        logger.error(f"Error in hospital finder: {e}")
        return "Please contact 108 immediately for hospital assistance."
