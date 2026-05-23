import json
import logging
from typing import Dict, Any
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from config.settings import GROQ_API_KEY, MODEL_NAME, MAX_TOKENS
from config.prompts.emergency_prompt import EMERGENCY_PROMPT

logger = logging.getLogger(__name__)

def run_emergency(triggered_symptom: str) -> Dict[str, Any]:
    """
    Handles high-risk/emergency scenarios. Provides immediate, critical
    first-aid and transport advice using the LLM.
    """
    try:
        # Load our Groq model with deterministic settings for high-safety situations
        ai_model = ChatGroq(
            api_key=GROQ_API_KEY, 
            model_name=MODEL_NAME, 
            max_tokens=MAX_TOKENS, 
            temperature=0.0  # Zero temperature ensures consistent, safer output
        )
        
        # Prepare emergency guidelines using the LangChain pipe operator
        prompt_template = PromptTemplate.from_template(EMERGENCY_PROMPT)
        processing_pipeline = prompt_template | ai_model
        
        # Invoke LLM to get safety guidelines
        ai_response = processing_pipeline.invoke({"triggered_symptom": triggered_symptom})
        raw_text_response = ai_response.content
        
        # Parse the JSON response
        try:
            if "```json" in raw_text_response:
                clean_json_string = raw_text_response.split("```json")[1].split("```")[0].strip()
            else:
                clean_json_string = raw_text_response.strip()
            parsed_data = json.loads(clean_json_string)
        except json.JSONDecodeError as je:
            logger.error(f"Failed to parse emergency JSON: {je}. Raw output was: {raw_text_response}")
            # Safe emergency default instructions if JSON parsing fails
            parsed_data = {
                "emergency_response": f"EMERGENCY! {triggered_symptom} is a critical symptom. Please visit the nearest clinic immediately.",
                "steps": ["Call for help", "Find a local vehicle or transport", "Go to the nearest primary health center"],
                "call_emergency": True
            }
            
        return {
            "emergency_response": parsed_data.get("emergency_response"),
            "steps": parsed_data.get("steps", []),
            "call_emergency": True
        }
    except Exception as e:
        logger.error(f"Critical error in emergency agent: {e}")
        return {
            "emergency_response": "SYSTEM ERROR: CRITICAL EMERGENCY. PLEASE GO TO A CLINIC OR HOSPITAL INSTANTLY.",
            "steps": ["Seek professional medical attention immediately"],
            "call_emergency": True
        }