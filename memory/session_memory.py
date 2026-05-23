import logging
from typing import Dict, Any, List
from database.db_connector import get_connection

logger = logging.getLogger(__name__)

# In-memory notepad for the current session
current_session: Dict[str, Any] = {
    "patient_id": None,
    "patient_name": None,
    "symptoms": [],
    "severity": None,
    "case_type": None
}

def start_session(patient_id: int, patient_name: str) -> None:
    """Start a new session in memory."""
    global current_session
    current_session = {
        "patient_id": patient_id,
        "patient_name": patient_name,
        "symptoms": [],
        "severity": None,
        "case_type": None
    }
    logger.info(f"Started session for patient {patient_name} (ID: {patient_id})")

def add_symptom(symptom: str) -> None:
    """Add a symptom to the current session."""
    global current_session
    if symptom not in current_session["symptoms"]:
        current_session["symptoms"].append(symptom)
        logger.info(f"Added symptom: {symptom}")

def set_severity(severity: str) -> None:
    """Set the severity for the current session."""
    global current_session
    current_session["severity"] = severity
    logger.info(f"Severity set to: {severity}")

def set_case_type(case_type: str) -> None:
    """Set the case type for the current session."""
    global current_session
    current_session["case_type"] = case_type
    logger.info(f"Case type set to: {case_type}")

def get_current_session() -> Dict[str, Any]:
    """Retrieve the current session notepad."""
    global current_session
    return current_session

def end_session(summary: str) -> int:
    """Saves session to DB, clears memory, and returns the session_id."""
    global current_session
    patient_id = current_session.get("patient_id")
    
    if not patient_id:
        logger.warning("Attempted to end session without a patient_id.")
        return -1
        
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Save session
        cursor.execute("""
            INSERT INTO sessions (patient_id, severity, case_type, summary)
            VALUES (?, ?, ?, ?)
        """, (patient_id, current_session.get("severity"), current_session.get("case_type"), summary))
        
        session_id = cursor.lastrowid
        
        # Save symptoms
        for symptom in current_session["symptoms"]:
            # Note: risk_score defaults to 0 here; it could be expanded if tracked per symptom
            cursor.execute("""
                INSERT INTO symptoms (session_id, symptom, risk_score)
                VALUES (?, ?, ?)
            """, (session_id, symptom, 0))
            
        conn.commit()
        conn.close()
        logger.info(f"Session {session_id} ended and saved for patient {patient_id}.")
        
        # Clear memory
        current_session = {
            "patient_id": None,
            "patient_name": None,
            "symptoms": [],
            "severity": None,
            "case_type": None
        }
        
        return session_id
    except Exception as e:
        logger.error(f"Error ending session: {e}")
        raise