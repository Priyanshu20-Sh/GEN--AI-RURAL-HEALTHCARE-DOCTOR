import json
import logging
from typing import Dict, Any
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from config.settings import GROQ_API_KEY, MODEL_NAME, MAX_TOKENS, TEMPERATURE
from config.prompts.intake_prompt import INTAKE_PROMPT
from memory.patient_memory import save_patient
from memory.session_memory import start_session

logger = logging.getLogger(__name__)

def run_intake(user_message: str) -> Dict[str, Any]:
    """
    Extracts the patient's basic information (name, age, village, complaint)
    from their message, registers them in the database, and starts a session.
    """
    try:
        # Load our Groq model with configuration settings
        ai_model = ChatGroq(
            api_key=GROQ_API_KEY, 
            model_name=MODEL_NAME, 
            max_tokens=MAX_TOKENS, 
            temperature=TEMPERATURE
        )
        
        # Prepare the prompt template and link it to the model using LangChain's pipe operator
        prompt_template = PromptTemplate.from_template(INTAKE_PROMPT)
        processing_pipeline = prompt_template | ai_model
        
        # Call the pipeline to extract patient details
        ai_response = processing_pipeline.invoke({"user_message": user_message})
        raw_text_response = ai_response.content
        
        # Try to parse the JSON returned by the model
        try:
            if "```json" in raw_text_response:
                clean_json_string = raw_text_response.split("```json")[1].split("```")[0].strip()
            else:
                clean_json_string = raw_text_response.strip()
            parsed_data = json.loads(clean_json_string)
        except json.JSONDecodeError as je:
            logger.error(f"Failed to parse intake JSON: {je}. Raw output was: {raw_text_response}")
            # Fallback if the LLM output is not formatted as valid JSON
            parsed_data = {"name": "Unknown", "age": "Unknown", "village": "Unknown", "complaint": user_message}
            
        # Register the new patient in our SQLite database
        patient_id = save_patient(
            name=parsed_data.get("name", "Unknown"),
            age=parsed_data.get("age", "Unknown"),
            phone="Unknown",
            village=parsed_data.get("village", "Unknown")
        )
        
        # Open a new live patient session
        start_session(patient_id, parsed_data.get("name", "Unknown"))
        
        return {
            "patient_id": patient_id,
            "name": parsed_data.get("name"),
            "age": parsed_data.get("age"),
            "village": parsed_data.get("village"),
            "complaint": parsed_data.get("complaint"),
            "raw_response": raw_text_response
        }
    except Exception as e:
        logger.error(f"Error in intake agent: {e}")
        return {"error": str(e)}
