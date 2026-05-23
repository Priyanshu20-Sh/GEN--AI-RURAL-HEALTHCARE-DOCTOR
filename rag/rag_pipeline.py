import logging
import os
from rag.loader import load_documents, split_text
from rag.embeddings import get_embeddings
from rag.vector_store import save_vector_store, load_vector_store
from rag.retriever import retrieve

logger = logging.getLogger(__name__)

# Attempt to load vectorstore in memory for the pipeline
try:
    _embeddings = get_embeddings()
    _vectorstore = load_vector_store(_embeddings)
except Exception as e:
    logger.error(f"Failed to initialize RAG models: {e}")
    _vectorstore = None
    _embeddings = None

def build_knowledge_base(pdf_path: str = "dsa664.pdf") -> bool:
    """Loads a PDF, creates embeddings, and saves FAISS index."""
    global _vectorstore, _embeddings
    try:
        logger.info(f"Building knowledge base from {pdf_path}...")
        
        if not os.path.exists(pdf_path):
            logger.error(f"File {pdf_path} does not exist.")
            return False
            
        docs = load_documents(pdf_path)
        if not docs:
            return False
            
        chunks = split_text(docs)
        if not _embeddings:
            _embeddings = get_embeddings()
            
        _vectorstore = save_vector_store(chunks, _embeddings)
        logger.info("Knowledge base built successfully.")
        return True
    except Exception as e:
        logger.error(f"Error building knowledge base: {e}")
        return False

def get_medical_context(query: str) -> str:
    """Retrieves relevant medical text from FAISS based on the query."""
    try:
        if _vectorstore is None:
            logger.warning("Vectorstore is not loaded. Cannot retrieve context.")
            return ""
        return retrieve(query, _vectorstore)
    except Exception as e:
        logger.error(f"Error getting medical context: {e}")
        return ""
