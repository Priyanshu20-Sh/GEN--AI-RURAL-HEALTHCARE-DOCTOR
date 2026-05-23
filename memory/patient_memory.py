import logging
from typing import Optional, List, Dict, Any
from database.db_connector import get_connection

logger = logging.getLogger(__name__)

def save_patient(name: str, age: str, phone: str, village: str) -> int:
    """Save a new patient to the database"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO patients (name, age, phone, village)
            VALUES (?, ?, ?, ?)
        """, (name, age, phone, village))
        conn.commit()
        patient_id = cursor.lastrowid
        conn.close()
        logger.info(f"Patient {name} saved with ID {patient_id}")
        return patient_id
    except Exception as e:
        logger.error(f"Error saving patient: {e}")
        raise

def find_patient(name: str) -> Optional[Dict[str, Any]]:
    """Find a patient by name"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM patients WHERE name = ?
        """, (name,))
        patient = cursor.fetchone()
        conn.close()
        
        if patient:
            return dict(patient)
        return None
    except Exception as e:
        logger.error(f"Error finding patient: {e}")
        raise

def patient_exists(name: str) -> bool:
    """Check if patient already exists"""
    patient = find_patient(name)
    return patient is not None

def get_patient_history(patient_id: int) -> List[Dict[str, Any]]:
    """Get all past sessions for a patient"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM sessions WHERE patient_id = ?
            ORDER BY created_at DESC
        """, (patient_id,))
        history = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in history]
    except Exception as e:
        logger.error(f"Error getting patient history: {e}")
        raise

def get_patient_risk_trends(patient_id: int) -> List[Dict[str, Any]]:
    """
    Advanced SQL JOIN to fetch a timeline of a patient's risk scores and outcomes
    combining sessions, symptoms, and reports.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT 
                s.id as session_id,
                s.created_at as visit_date,
                s.severity,
                COUNT(sym.id) as symptom_count,
                MAX(sym.risk_score) as highest_risk_score,
                r.emergency_flag,
                r.diagnosis
            FROM sessions s
            LEFT JOIN symptoms sym ON s.id = sym.session_id
            LEFT JOIN reports r ON s.id = r.session_id
            WHERE s.patient_id = ?
            GROUP BY s.id
            ORDER BY s.created_at ASC
        """
        
        cursor.execute(query, (patient_id,))
        trends = cursor.fetchall()
        conn.close()
        
        logger.info(f"Retrieved advanced risk trends for patient {patient_id}")
        return [dict(row) for row in trends]
    except Exception as e:
        logger.error(f"Error getting risk trends: {e}")
        return []