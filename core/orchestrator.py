import logging
from core.state_manager import get_stage, set_stage, reset
from core.router import route
from memory.session_memory import get_current_session, add_symptom
from memory.patient_memory import patient_exists
from agents.intake_agent import run_intake
from agents.triage_agent import run_triage
from agents.diagnosis_agent import run_diagnosis
from agents.emergency_agent import run_emergency
from agents.report_agent import generate_report
from agents.followup_agent import ask_followup, reset_followup
from tools.hospital_finder import find_nearest_hospital

logger = logging.getLogger(__name__)

def run(user_message: str) -> str:
    """
    Main orchestrator that acts as the brain of our medical assistant.
    It takes the user's message, figures out which agent should run next,
    and returns a friendly response back to the user.
    """
    try:
        # Check what stage our session is currently in (e.g. intake, triage, diagnosis)
        current_stage = get_stage()
        
        # Decide which agent needs to run next based on the message and the current stage
        next_agent = route(user_message, current_stage)
        logger.info(f"Routing current session to agent: {next_agent}")
        
        session = get_current_session().copy()
        
        # Case 1: Active Emergency is detected
        if next_agent == "emergency":
            set_stage("done")
            em_res = run_emergency(user_message)
            hosp_info = find_nearest_hospital(session.get("village", "unknown"))
            
            # Log the emergency session to our database
            from memory.session_memory import end_session
            end_session(f"CRITICAL EMERGENCY: {em_res.get('emergency_response')}")
            
            return f"{em_res.get('emergency_response')}\nSteps: {em_res.get('steps')}\n{hosp_info}"
            
        # Case 2: Patient Intake stage (gathering basic information)
        elif next_agent == "intake":
            user_msg_lower = user_message.lower().strip()
            # If the user says no more symptoms, we move directly to triage
            if user_msg_lower in ["no", "nope", "nothing", "none", "no thanks", "nothing else"]:
                set_stage("triage")
                return run(user_message)
                
            intake_res = run_intake(user_message)
            if "error" in intake_res:
                return "I'm having trouble understanding. Could you please rephrase?"
                
            # Add any extracted symptoms to the session's symptom list
            complaint = intake_res.get("complaint", "")
            if complaint and complaint.lower() not in ["none", "no", "nothing", "unknown"]:
                add_symptom(complaint)
            
            # Keep asking follow-up questions until we have enough symptom details
            session = get_current_session().copy()
            followup_q = ask_followup(session.get("symptoms", []))
            if followup_q:
                return followup_q
                
            # If no more follow-up questions are needed, proceed to triage
            set_stage("triage")
            return run("")
            
        # Case 3: Triage stage (evaluating severity and risk)
        elif next_agent == "triage":
            triage_res = run_triage(session.get("symptoms", []))
            
            # Check if triage flagged a critical emergency
            if triage_res.get("is_emergency"):
                set_stage("done")
                em_res = run_emergency(triage_res.get("triggered_by", "severe symptom"))
                hosp_info = find_nearest_hospital(session.get("patient_name", "unknown"))
                
                from memory.session_memory import end_session
                end_session(f"CRITICAL EMERGENCY: {em_res.get('emergency_response')}")
                
                return f"CRITICAL: {em_res.get('emergency_response')}\n{hosp_info}"
                
            # If no emergency, move to the diagnosis stage
            set_stage("diagnosis")
            return run("")
            
        # Case 4: Diagnosis stage (retrieving medical info and analyzing)
        elif next_agent == "diagnosis":
            diag_res = run_diagnosis(session.get("symptoms", []), {"name": session.get("patient_name")})
            set_stage("report")
            
            resp = f"**Possible Diagnosis:** {diag_res.get('diagnosis')}\n\n**Recommendation:** {diag_res.get('recommendation')}"
            
            # Generate the medical report immediately
            report_msg = run("")
            return resp + "\n\n" + report_msg
            
        # Case 5: Report generation stage
        elif next_agent == "report":
            set_stage("done")
            rep_res = generate_report(session)
            return f"Session Complete. Report logged.\n\nSummary: {rep_res.get('report_text')}"
            
        # Case 6: Finished session state
        elif next_agent == "done":
            reset()
            reset_followup()
            return "How else can I help you today?"
            
        return "I am not sure how to handle this state."
    except Exception as e:
        logger.error(f"Orchestrator error: {e}")
        return "A critical system error occurred. Please consult a doctor."
