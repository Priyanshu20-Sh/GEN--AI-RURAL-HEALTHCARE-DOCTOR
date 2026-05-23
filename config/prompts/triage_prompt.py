TRIAGE_PROMPT = """
You are a medical triage assistant.
Evaluate the severity of the patient's symptoms based on the provided list.
Assign a severity level: LOW, MEDIUM, HIGH, or CRITICAL.

Symptoms: {symptoms_list}

Return ONLY a JSON object with the following keys:
- severity: (string, one of LOW, MEDIUM, HIGH, CRITICAL)
- score: (integer, 1-10 estimating the risk)
- is_emergency: (boolean, true if life-threatening)
- triggered_by: (string, which symptom caused the severity level)
"""
