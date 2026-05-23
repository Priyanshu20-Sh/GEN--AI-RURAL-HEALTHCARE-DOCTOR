import json
import logging
from typing import List, Dict, Any
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from config.settings import GROQ_API_KEY, MODEL_NAME, MAX_TOKENS, TEMPERATURE
from config.prompts.diagnosis_prompt import DIAGNOSIS_PROMPT
from rag.rag_pipeline import get_medical_context
from safety.response_validator import validate_response

logger = logging.getLogger(__name__)

def run_diagnosis(symptoms_list: List[str], patient_info: Dict[str, Any]) -> Dict[str, Any]:
    """
    Retrieves reference medical protocols (via local PDF RAG and DuckDuckGo search),
    runs the LLM to get a safe diagnosis/recommendation, and passes it through safety guards.
    """
    try:
        patient_symptoms_text = ", ".join(symptoms_list)
        patient_details_text = f"Name: {patient_info.get('name')}, Age: {patient_info.get('age')}"
        
        # 1. Look up guidelines from the uploaded medical PDF report
        medical_context = get_medical_context(patient_symptoms_text)
       
        # 2. Look up additional protocols from search engine
        from tools.web_search import search_web
        web_context = search_web(patient_symptoms_text)
        
        # 3. Combine both PDF and Web search context
        combined_context = "PDF CONTEXT:\n"
        if medical_context:
            combined_context += medical_context + "\n\n"
        else:
            combined_context += "No local PDF context found.\n\n"
            
        combined_context += "WEB CONTEXT:\n"
        if web_context and "No recent context found" not in web_context:
            combined_context += web_context
        else:
            combined_context += "No specific web protocol found. Rely on general cautious medical knowledge."
            
        # 4. Initialize our AI model
        ai_model = ChatGroq(
            api_key=GROQ_API_KEY, 
            model_name=MODEL_NAME, 
            max_tokens=MAX_TOKENS, 
            temperature=TEMPERATURE
        )
        
        # 5. Format our prompt and call the LLM using LangChain's pipe syntax
        prompt_template = PromptTemplate.from_template(DIAGNOSIS_PROMPT)
        processing_pipeline = prompt_template | ai_model
        
        ai_response = processing_pipeline.invoke({
            "patient_info": patient_details_text,
            "symptoms_list": patient_symptoms_text,
            "medical_context": combined_context
        })
        
        raw_text_response = ai_response.content
        
        # 6. Parse JSON safely from the response
        try:
            if "```json" in raw_text_response:
                clean_json_string = raw_text_response.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_text_response:
                clean_json_string = raw_text_response.split("```")[1].split("```")[0].strip()
            else:
                clean_json_string = raw_text_response.strip()
            parsed_data = json.loads(clean_json_string)
        except json.JSONDecodeError as je:
            logger.error(f"Failed to parse diagnosis JSON: {je}. Raw output was: {raw_text_response}")
            parsed_data = {
                "diagnosis": "Could not formulate a safe diagnosis automatically.", 
                "recommendation": "Please consult a healthcare professional immediately."
            }
            
        # 7. Check if the AI recommendation is medically safe (no absolute/dangerous promises)
        safety_check = validate_response(parsed_data.get("recommendation", ""), patient_symptoms_text)
        
        return {
            "diagnosis": parsed_data.get("diagnosis", ""),
            "recommendation": safety_check["response"],
            "raw_response": raw_text_response,
            "is_safe": safety_check["is_safe"]
        }
    except Exception as e:
        logger.error(f"Error in diagnosis agent: {e}")
        return {
            "error": str(e), 
            "is_safe": False, 
            "recommendation": "An error occurred. Please consult a doctor immediately."
        }
