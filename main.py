import sys
import logging
from core.orchestrator import run
from core.state_manager import reset
from agents.followup_agent import reset_followup
from database.db_connector import init_db
from rag.rag_pipeline import build_knowledge_base

# Configure standard terminal logging to ERROR so it doesn't clutter chat
logging.basicConfig(level=logging.ERROR)

def start_terminal():
    """Simple terminal chat loop for the Rural Healthcare AI."""
    print("="*60)
    print("  Welcome to the Rural Healthcare AI Assistant")
    print("Initializing Database & Knowledge Base... Please wait.")
    print("="*60)
    
    # Ask for a PDF report
    pdf_path = input("Do you have a medical report PDF to upload? (Enter file path, or just press Enter for no): ").strip()
    
    # Initialize necessary data before starting the chat
    try:
        init_db()
        if pdf_path:
            print("Building knowledge base from your PDF...")
            build_knowledge_base(pdf_path) # Build knowledge base from the provided medical pdf
        else:
            print("No PDF uploaded. The system will rely purely on general medical knowledge and web search.")
    except Exception as error_message:
        print(f"Startup warning: {error_message}")
        
    print("\nSystem Ready! Type 'exit' to quit or 'reset' for a new patient.\n")
    
    # This loop keeps the chat running until the user types 'exit'
    while True:
        try:
            # Get input from the user
            patient_message = input("\nPatient: ").strip()
            
            # Check for special commands
            if patient_message.lower() == 'exit':
                print("Goodbye. Stay safe!")
                break
                
            if patient_message.lower() == 'reset':
                reset()
                reset_followup()
                print("--- Session Reset ---")
                continue
                
            if not patient_message:
                continue
                
            print("\nAI Thinking...")
            # Run the AI orchestrator to process the patient's message
            ai_response = run(patient_message)
            
            print(f"\nAI Doctor:\n{ai_response}")
            
        except KeyboardInterrupt:
            print("\nExiting. Goodbye!")
            sys.exit(0)
        except Exception as error_message:
            print(f"\n[Error] {error_message}")

if __name__ == "__main__":
    start_terminal()
