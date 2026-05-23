import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Simple local dictionary of common rural medicines
DRUG_DB = {
    "paracetamol": {
        "name": "Paracetamol",
        "use": "Fever, mild to moderate pain",
        "dosage": "500mg every 4-6 hours (max 4g/day for adults)",
        "warnings": "Do not exceed maximum dose. Avoid alcohol."
    },
    "ibuprofen": {
        "name": "Ibuprofen",
        "use": "Pain, inflammation, fever",
        "dosage": "200-400mg every 4-6 hours (max 1200mg/day OTC)",
        "warnings": "Take with food. Do not use if history of stomach ulcers."
    },
    "ors": {
        "name": "Oral Rehydration Salts (ORS)",
        "use": "Dehydration due to diarrhea or vomiting",
        "dosage": "Sip continuously after each loose stool",
        "warnings": "Mix strictly with clean/boiled water."
    },
    "metformin": {
        "name": "Metformin",
        "use": "Type 2 Diabetes",
        "dosage": "Prescription required. Usually 500mg once or twice daily with meals.",
        "warnings": "Consult doctor before use. Risk of lactic acidosis."
    },
    "amoxicillin": {
        "name": "Amoxicillin",
        "use": "Bacterial infections",
        "dosage": "Prescription required. Complete the full course.",
        "warnings": "Do not use for viral infections. Check for penicillin allergies."
    }
}

def get_drug_info(drug_name: str) -> Dict[str, Any]:
    """Retrieve drug information from local DB."""
    try:
        drug_name_lower = drug_name.lower().strip()
        info = DRUG_DB.get(drug_name_lower)
        
        if info:
            logger.info(f"Drug info retrieved for: {drug_name}")
            return info
        else:
            logger.warning(f"Drug not found in DB: {drug_name}")
            return {"error": f"Drug '{drug_name}' not found in the local database."}
    except Exception as e:
        logger.error(f"Error accessing drug DB: {e}")
        return {"error": str(e)}
