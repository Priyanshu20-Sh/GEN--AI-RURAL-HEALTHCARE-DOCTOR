import json
import logging
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from typing import Dict, Any
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from config.settings import GROQ_API_KEY, MODEL_NAME, MAX_TOKENS, TEMPERATURE
from database.db_connector import get_connection

logger = logging.getLogger(__name__)

def generate_report(session_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Summarizes the entire medical session into a final report using Groq,
    creates a symptom severity chart, and logs everything to the database.
    """
    try:
        # 1. Create a visual bar chart of the reported symptoms (if any exist)
        patient_symptoms = session_data.get("symptoms", [])
        if patient_symptoms:
            # Load symptoms into a pandas DataFrame for simple manipulation
            symptom_df = pd.DataFrame(patient_symptoms, columns=["Symptom"])
            
            # Map a mock severity score using numpy based on symptom text length
            mock_scores = [len(symptom_name) + 2 for symptom_name in symptom_df['Symptom']]
            symptom_df['Severity_Score'] = np.array(mock_scores)
            
            # Set up the Matplotlib chart styling and layout
            plt.style.use('ggplot')
            fig, ax = plt.subplots(figsize=(8, 5))
            
            bar_chart = ax.bar(symptom_df['Symptom'], symptom_df['Severity_Score'], color='#1f77b4', edgecolor='black')
            ax.set_title('Patient Symptom Severity Analytics', fontsize=14, fontweight='bold', pad=15)
            ax.set_ylabel('Severity Risk Score (1-10)', fontsize=12)
            ax.set_xlabel('Reported Symptoms', fontsize=12)
            ax.set_ylim(0, 10)
            
            plt.xticks(rotation=45, ha='right')
            ax.bar_label(bar_chart, padding=3, fontweight='bold')
                            
            plt.tight_layout()
            
            # Save the chart image inside the database/charts directory
            os.makedirs("database/charts", exist_ok=True)
            chart_path = f"database/charts/session_{session_data.get('session_id', 'unknown')}_chart.png"
            plt.savefig(chart_path, dpi=300)
            plt.close()
            logger.info(f"Generated symptom severity chart at: {chart_path}")

        # 2. Invoke Groq to summarize the session into a clean report
        prompt_text = """
        Summarize the following medical session into a clean, professional report.
        Patient ID: {patient_id}
        Symptoms: {symptoms}
        Severity: {severity}
        
        Return ONLY a JSON object:
        - report_text: (string, the final summary)
        - recommendation: (string)
        """
        
        llm = ChatGroq(
            api_key=GROQ_API_KEY, 
            model_name=MODEL_NAME, 
            max_tokens=MAX_TOKENS, 
            temperature=TEMPERATURE
        )
        
        # Build prompt template and link with pipe operator
        prompt_template = PromptTemplate.from_template(prompt_text)
        chain = prompt_template | llm
        
        response = chain.invoke({
            "patient_id": session_data.get("patient_id"),
            "symptoms": session_data.get("symptoms"),
            "severity": session_data.get("severity")
        })
        
        raw_response = response.content
        
        # 3. Parse JSON safely from LLM output
        try:
            if "```json" in raw_response:
                clean_json = raw_response.split("```json")[1].split("```")[0].strip()
            else:
                clean_json = raw_response.strip()
            data = json.loads(clean_json)
        except json.JSONDecodeError:
            logger.warning("Failed to parse report JSON, falling back to raw response text.")
            data = {"report_text": raw_response, "recommendation": "Please consult a doctor."}

        # 4. Save and close the active session in SQLite
        from memory.session_memory import end_session
        session_id = end_session(data.get("report_text", ""))
        
        # 5. Insert the finalized report details into SQLite
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO reports (session_id, diagnosis, recommendation, emergency_flag)
            VALUES (?, ?, ?, ?)
        """, (
            session_id if session_id != -1 else None, 
            data.get("report_text", ""), 
            data.get("recommendation", ""), 
            1 if session_data.get("severity") == "CRITICAL" else 0
        ))
        conn.commit()
        conn.close()
        
        return {
            "report_text": data.get("report_text"),
            "session_id": session_id,
            "severity": session_data.get("severity"),
            "recommendation": data.get("recommendation"),
            "chart_path": chart_path if patient_symptoms else None
        }
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return {"error": str(e)}
