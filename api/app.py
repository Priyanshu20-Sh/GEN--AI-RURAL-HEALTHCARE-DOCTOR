import logging
from fastapi import FastAPI, HTTPException, UploadFile, File
import shutil
import os
from pydantic import BaseModel
from core.orchestrator import run
from core.state_manager import reset
from agents.followup_agent import reset_followup
from database.db_connector import init_db
from rag.rag_pipeline import build_knowledge_base

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize DB on startup
init_db()

# Optionally build RAG index if dsa664.pdf exists
build_knowledge_base()

app = FastAPI(
    title="Rural Healthcare AI API",
    description="Production-grade backend for the Rural Healthcare AI System.",
    version="1.0.0"
)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint interacting with the Orchestrator."""
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty.")
            
        logger.info(f"Received API chat message: {request.message}")
        response_text = run(request.message)
        
        return ChatResponse(response=response_text)
    except Exception as e:
        logger.error(f"API Error in /chat: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.post("/reset")
async def reset_endpoint():
    """Resets the state manager for a new patient session."""
    try:
        reset()
        reset_followup()
        return {"status": "success", "message": "Session state has been reset."}
    except Exception as e:
        logger.error(f"API Error in /reset: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.post("/upload-report")
async def upload_report(file: UploadFile = File(...)):
    """Uploads a patient's medical PDF report and updates the knowledge base."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    try:
        file_path = f"uploaded_{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        logger.info(f"Report uploaded: {file.filename}")
        
        # Build RAG with the uploaded PDF
        success = build_knowledge_base(file_path)
        if success:
            return {"status": "success", "message": "Knowledge base updated with the new report."}
        else:
            raise HTTPException(status_code=500, detail="Failed to process the PDF.")
    except Exception as e:
        logger.error(f"Error uploading report: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error processing upload")

# Run via: uvicorn api.app:app --reload
