import streamlit as st
import os
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import numpy as np

# Set Streamlit Page Config
st.set_page_config(
    page_title="Rural Healthcare AI Portal",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Core Imports
from database.db_connector import init_db, get_connection
from rag.rag_pipeline import build_knowledge_base, get_medical_context
from core.orchestrator import run
from core.state_manager import get_stage, set_stage, reset as reset_state
from agents.followup_agent import reset_followup
from memory.session_memory import get_current_session, start_session, add_symptom
from memory.patient_memory import find_patient, save_patient, get_patient_risk_trends
from safety.risk_engine import calculate_risk
from safety.emergency_rules import check_for_emergency

# Initialize Database on startup
init_db()

# Custom Beautiful CSS for Premium Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Header & Title style */
    .portal-header {
        font-weight: 700;
        background: linear-gradient(135deg, #4f46e5 0%, #10b981 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 20px;
    }
    
    /* Sleek card container */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(5px);
        margin-bottom: 15px;
    }
    
    /* Sidebar styling override */
    [data-testid="stSidebar"] {
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    /* Custom Chat bubbles */
    .chat-bubble-patient {
        background-color: #4f46e5;
        color: #ffffff;
        padding: 12px 16px;
        border-radius: 18px 18px 2px 18px;
        margin: 10px 0;
        text-align: right;
        display: inline-block;
        float: right;
        clear: both;
        max-width: 80%;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .chat-bubble-doctor {
        background-color: #1e293b;
        color: #f1f5f9;
        padding: 12px 16px;
        border-radius: 18px 18px 18px 2px;
        margin: 10px 0;
        text-align: left;
        display: inline-block;
        float: left;
        clear: both;
        max-width: 80%;
        border-left: 4px solid #10b981;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Custom Timeline for Steps */
    .timeline-item {
        border-left: 2px solid #3b82f6;
        margin-left: 10px;
        padding-left: 20px;
        position: relative;
        padding-bottom: 15px;
    }
    
    .timeline-item::before {
        content: '';
        width: 10px;
        height: 10px;
        background-color: #3b82f6;
        border-radius: 50%;
        position: absolute;
        left: -6px;
        top: 5px;
    }
    
    .severity-low {
        color: #10b981;
        font-weight: bold;
    }
    .severity-medium {
        color: #f59e0b;
        font-weight: bold;
    }
    .severity-critical {
        color: #ef4444;
        font-weight: bold;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session States
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "audit_logs" not in st.session_state:
    st.session_state.audit_logs = [
        {"icon": "🚀", "title": "System Ready", "desc": "Rural Healthcare AI orchestrator initialized."}
    ]

if "patient_registered" not in st.session_state:
    st.session_state.patient_registered = False

if "current_patient_id" not in st.session_state:
    st.session_state.current_patient_id = None

if "current_patient_name" not in st.session_state:
    st.session_state.current_patient_name = "Unknown"

# Reset Session Function
def trigger_reset():
    reset_state()
    reset_followup()
    st.session_state.chat_history = []
    st.session_state.audit_logs = [
        {"icon": "🔄", "title": "Session Reset", "desc": "Chat history and multi-agent stage reset to Intake."}
    ]
    st.session_state.patient_registered = False
    st.session_state.current_patient_id = None
    st.session_state.current_patient_name = "Unknown"
    st.success("Session reset successfully!")

# MAIN PANEL LAYOUT
st.markdown("<h1 class='portal-header'>🩺 Rural Healthcare AI Assistant</h1>", unsafe_allow_html=True)
st.write("A production-grade, multi-agent clinical decision support portal built for rural communities.")

# SIDEBAR: Patient Intake & RAG Uploader
with st.sidebar:
    st.markdown("### 📋 Patient Onboarding")
    if not st.session_state.patient_registered:
        name = st.text_input("Full Name", placeholder="e.g. Ramesh Kumar")
        age = st.text_input("Age", placeholder="e.g. 45")
        village = st.text_input("Village Name", placeholder="e.g. Pipli")
        phone = st.text_input("Phone Number (Optional)", placeholder="e.g. 9876543210")
        
        submit_btn = st.button("Register Patient", use_container_width=True)
        
        if submit_btn:
            if name and age and village:
                # Check if exists or save new
                exists = find_patient(name)
                if exists:
                    patient_id = exists["id"]
                    st.session_state.current_patient_name = exists["name"]
                    st.info(f"Existing patient found (ID: {patient_id})")
                else:
                    patient_id = save_patient(name, age, phone if phone else "Unknown", village)
                    st.session_state.current_patient_name = name
                    st.success(f"New patient registered (ID: {patient_id})")
                
                st.session_state.current_patient_id = patient_id
                st.session_state.patient_registered = True
                start_session(patient_id, name)
                
                st.session_state.audit_logs.append({
                    "icon": "📝",
                    "title": "Patient Registered",
                    "desc": f"Intake complete: {name}, {age} years, from village {village}."
                })
                st.rerun()
            else:
                st.error("Please fill in Name, Age, and Village!")
    else:
        st.markdown(f"""
        <div class="glass-card">
            <h4>👤 Active Patient</h4>
            <hr style="margin: 8px 0; border: 0; border-top: 1px solid rgba(255,255,255,0.2);">
            <b>ID:</b> {st.session_state.current_patient_id}<br>
            <b>Name:</b> {st.session_state.current_patient_name}<br>
            <b>Stage:</b> <span class="severity-medium">{get_stage().upper()}</span>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🔄 Start New Patient"):
            trigger_reset()
            st.rerun()
            
    st.markdown("---")
    st.markdown("### 📂 Reference Medical PDF Upload")
    uploaded_file = st.file_uploader("Upload patient medical report PDF to enhance diagnosis:", type=["pdf"])
    
    if uploaded_file:
        file_path = f"uploaded_{uploaded_file.name}"
        # Save locally
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        with st.spinner("Rebuilding knowledge base from medical report PDF..."):
            success = build_knowledge_base(file_path)
            if success:
                st.success("FAISS Knowledge Base updated successfully!")
                st.session_state.audit_logs.append({
                    "icon": "📚",
                    "title": "Knowledge Base Built",
                    "desc": f"Successfully indexed PDF report '{uploaded_file.name}' into vector database."
                })
            else:
                st.error("Failed to build knowledge base from report.")

# Tab setup
tab_chat, tab_database, tab_analytics = st.tabs(["💬 Consultation Portal", "🗄️ Database Browser", "📊 Clinical Analytics"])

# TAB 1: Chat and Audit Step-by-Step Inspector
with tab_chat:
    col_chat, col_inspect = st.columns([7, 5])
    
    with col_chat:
        st.markdown("### 💬 Live Medical Consultation")
        
        # Display chat history using beautiful HTML/CSS blocks
        chat_container = st.container(height=500)
        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "patient":
                    st.markdown(f'<div class="chat-bubble-patient">{message["content"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="chat-bubble-doctor">{message["content"]}</div>', unsafe_allow_html=True)
        
        # Chat input
        if not st.session_state.patient_registered:
            st.warning("⚠️ Please register the patient in the sidebar before beginning the chat!")
        else:
            patient_msg = st.chat_input("Describe the symptoms...")
            if patient_msg:
                # Add to chat history
                st.session_state.chat_history.append({"role": "patient", "content": patient_msg})
                
                # Dynamic Audit Logging (Real-time Step-by-step Audit)
                st.session_state.audit_logs.append({
                    "icon": "📥",
                    "title": "Message Received",
                    "desc": f"Patient said: '{patient_msg}'"
                })
                
                # Check for Emergency rules
                em_check = check_for_emergency(patient_msg)
                if em_check["is_emergency"]:
                    st.session_state.audit_logs.append({
                        "icon": "🚨",
                        "title": "Emergency Check",
                        "desc": f"RED FLAG TRIGGERED: '{em_check['triggered_by']}'!"
                    })
                else:
                    st.session_state.audit_logs.append({
                        "icon": "✅",
                        "title": "Emergency Check",
                        "desc": "No immediate clinical red flags triggered in patient input."
                    })
                
                # Audit stage routing
                prev_stage = get_stage()
                st.session_state.audit_logs.append({
                    "icon": "🔍",
                    "title": "Router Check",
                    "desc": f"Current Stage: {prev_stage}. Evaluating routing logic..."
                })
                
                # Run the orchestrator
                with st.spinner("AI Medical Orchestrator processing..."):
                    doctor_response = run(patient_msg)
                
                current_session = get_current_session()
                symptoms_reported = ", ".join(current_session.get("symptoms", [])) if current_session.get("symptoms") else "None"
                active_stage = get_stage()
                
                st.session_state.audit_logs.append({
                    "icon": "🩺",
                    "title": "Orchestrator Routing Decision",
                    "desc": f"Routed logic completed. Current Session Symptoms: [{symptoms_reported}]. Severity calculated: {current_session.get('severity', 'LOW')}."
                })
                st.session_state.audit_logs.append({
                    "icon": "📝",
                    "title": f"Stage Transitioned",
                    "desc": f"Stage transitioned from {prev_stage.upper()} to {active_stage.upper()}."
                })
                
                # Add response to chat
                st.session_state.chat_history.append({"role": "doctor", "content": doctor_response})
                st.rerun()
                
    with col_inspect:
        st.markdown("### 🔍 Under-The-Hood: Step-by-Step Inspector")
        
        # Display session notepad
        session = get_current_session()
        severity_class = "severity-low"
        if session.get("severity") == "MEDIUM":
            severity_class = "severity-medium"
        elif session.get("severity") in ["HIGH", "CRITICAL"]:
            severity_class = "severity-critical"
            
        st.markdown(f"""
        <div class="glass-card">
            <h4>📋 Live Orchestrator State</h4>
            <table style="width:100%; font-size:14px; border-collapse: collapse;">
                <tr><td style="padding:4px; font-weight:600;">Active Stage:</td><td style="padding:4px;">{get_stage().upper()}</td></tr>
                <tr><td style="padding:4px; font-weight:600;">Symptom List:</td><td style="padding:4px;">{", ".join(session.get("symptoms", [])) if session.get("symptoms") else "None"}</td></tr>
                <tr><td style="padding:4px; font-weight:600;">Calculated Severity:</td><td style="padding:4px;"><span class="{severity_class}">{session.get("severity", "LOW")}</span></td></tr>
                <tr><td style="padding:4px; font-weight:600;">Case Type:</td><td style="padding:4px;">{session.get("case_type", "Unknown")}</td></tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### ⏳ Step Execution Audit Log")
        
        # Display timeline of step audit logs
        log_container = st.container(height=350)
        with log_container:
            for log in reversed(st.session_state.audit_logs):
                st.markdown(f"""
                <div class="timeline-item">
                    <span style="font-size:16px;">{log['icon']}</span> <b>{log['title']}</b><br>
                    <span style="font-size:12px; color:rgba(255,255,255,0.7);">{log['desc']}</span>
                </div>
                """, unsafe_allow_html=True)


# TAB 2: SQLite Database Table Browser
with tab_database:
    st.markdown("### 🗄️ Database Record Explorer")
    st.write("Browse patient records, visit sessions, extracted symptoms, and generated reports directly from the SQLite database (`healthcare.db`).")
    
    conn = get_connection()
    
    # Selection for which table to view
    tbl_choice = st.selectbox("Select SQLite Table to Browse:", ["Patients Records (patients)", "Visits Sessions (sessions)", "Reported Symptoms (symptoms)", "AI Diagnostics & Reports (reports)"])
    
    try:
        if tbl_choice == "Patients Records (patients)":
            df = pd.read_sql_query("SELECT * FROM patients ORDER BY created_at DESC", conn)
            st.dataframe(df, use_container_width=True)
        elif tbl_choice == "Visits Sessions (sessions)":
            df = pd.read_sql_query("""
                SELECT s.id as session_id, p.name as patient_name, s.severity, s.case_type, s.summary, s.created_at 
                FROM sessions s 
                LEFT JOIN patients p ON s.patient_id = p.id 
                ORDER BY s.created_at DESC
            """, conn)
            st.dataframe(df, use_container_width=True)
        elif tbl_choice == "Reported Symptoms (symptoms)":
            df = pd.read_sql_query("""
                SELECT sym.id as symptom_id, s.id as session_id, p.name as patient_name, sym.symptom, sym.risk_score 
                FROM symptoms sym
                LEFT JOIN sessions s ON sym.session_id = s.id
                LEFT JOIN patients p ON s.patient_id = p.id
                ORDER BY sym.id DESC
            """, conn)
            st.dataframe(df, use_container_width=True)
        elif tbl_choice == "AI Diagnostics & Reports (reports)":
            df = pd.read_sql_query("""
                SELECT r.id as report_id, s.id as session_id, p.name as patient_name, r.diagnosis, r.recommendation, r.emergency_flag, r.created_at
                FROM reports r
                LEFT JOIN sessions s ON r.session_id = s.id
                LEFT JOIN patients p ON s.patient_id = p.id
                ORDER BY r.created_at DESC
            """, conn)
            st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.error(f"Error reading database: {e}")
    finally:
        conn.close()


# TAB 3: Clinical Analytics & Data Trends
with tab_analytics:
    st.markdown("### 📊 Clinical & Risk Analytics")
    
    conn = get_connection()
    try:
        # Check if there are patient records
        patients_count = pd.read_sql_query("SELECT COUNT(*) as count FROM patients", conn)["count"].iloc[0]
        sessions_count = pd.read_sql_query("SELECT COUNT(*) as count FROM sessions", conn)["count"].iloc[0]
        
        if patients_count == 0 or sessions_count == 0:
            st.info("No clinical analytics available yet. Once patients go through consultations, metrics and trends will be plotted here.")
        else:
            col_metric1, col_metric2, col_metric3 = st.columns(3)
            with col_metric1:
                st.metric("Total Patients Served", patients_count)
            with col_metric2:
                st.metric("Total Visits/Sessions Logs", sessions_count)
            with col_metric3:
                critical_count = pd.read_sql_query("SELECT COUNT(*) as count FROM reports WHERE emergency_flag = 1", conn)["count"].iloc[0]
                st.metric("Critical Red Flags Detected", critical_count)
                
            st.markdown("---")
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                st.markdown("#### 🚨 Distribution of Severity Levels")
                df_sev = pd.read_sql_query("SELECT severity, COUNT(*) as count FROM sessions GROUP BY severity", conn)
                if not df_sev.empty:
                    fig, ax = plt.subplots(figsize=(6, 4))
                    # Map colors
                    colors = df_sev['severity'].map({'LOW': '#10b981', 'MEDIUM': '#f59e0b', 'HIGH': '#ef4444', 'CRITICAL': '#b91c1c'})
                    colors = colors.fillna('#3b82f6')
                    ax.pie(df_sev['count'], labels=df_sev['severity'], autopct='%1.1f%%', colors=colors, startangle=90, textprops={'fontsize': 10})
                    ax.axis('equal')
                    fig.patch.set_facecolor('none')
                    ax.set_facecolor('none')
                    st.pyplot(fig)
                else:
                    st.write("Insufficient data for severity breakdown.")
                    
            with col_chart2:
                st.markdown("#### 🦠 Most Frequently Reported Symptoms")
                df_sym = pd.read_sql_query("SELECT symptom, COUNT(*) as count FROM symptoms GROUP BY symptom ORDER BY count DESC LIMIT 8", conn)
                if not df_sym.empty:
                    fig, ax = plt.subplots(figsize=(6, 4))
                    ax.barh(df_sym['symptom'], df_sym['count'], color='#4f46e5', edgecolor='black')
                    ax.set_xlabel('Count', fontsize=10)
                    ax.invert_yaxis()  # top symptom first
                    plt.xticks(fontsize=8)
                    plt.yticks(fontsize=8)
                    plt.tight_layout()
                    st.pyplot(fig)
                else:
                    st.write("Insufficient data for symptom frequencies.")
                    
            # Risk trends for the active patient
            if st.session_state.patient_registered:
                st.markdown("---")
                st.markdown(f"#### 📈 Risk Timeline for Active Patient: **{st.session_state.current_patient_name}**")
                trends = get_patient_risk_trends(st.session_state.current_patient_id)
                if trends:
                    trend_df = pd.DataFrame(trends)
                    # Convert visit_date to string and rename for easier plotting
                    trend_df['visit_date'] = pd.to_datetime(trend_df['visit_date']).dt.strftime('%b %d, %Y')
                    
                    fig, ax = plt.subplots(figsize=(10, 4))
                    ax.plot(trend_df['visit_date'], trend_df['symptom_count'], marker='o', color='#3b82f6', label='Reported Symptoms Count', linewidth=2)
                    ax.set_ylabel('Symptom Count', color='#3b82f6')
                    ax.tick_params(axis='y', labelcolor='#3b82f6')
                    
                    # Create second axis for highest risk score if present
                    ax2 = ax.twinx()
                    ax2.plot(trend_df['visit_date'], trend_df['highest_risk_score'], marker='s', color='#f59e0b', label='Highest Symptom Risk Score', linewidth=2, linestyle='--')
                    ax2.set_ylabel('Symptom Risk Score', color='#f59e0b')
                    ax2.tick_params(axis='y', labelcolor='#f59e0b')
                    
                    plt.title('Clinical Symptom Load vs Risk Scores History', fontsize=12, fontweight='bold')
                    plt.tight_layout()
                    st.pyplot(fig)
                else:
                    st.write("No historical timeline logs found for this patient yet.")
    except Exception as e:
        st.error(f"Error rendering analytics: {e}")
    finally:
        conn.close()
