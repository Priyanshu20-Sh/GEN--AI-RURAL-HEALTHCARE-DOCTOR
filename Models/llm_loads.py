from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
import logging

logger = logging.getLogger(__name__)
load_dotenv()

try:
    llm_models = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"), temperature=0.6)
except Exception as e:
    logger.error(f"Failed to initialize ChatGroq model: {e}")
    raise