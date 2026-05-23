import os
import logging
from typing import List
from langchain_community.vectorstores import FAISS

logger = logging.getLogger(__name__)

FAISS_INDEX_PATH = "database/faiss_index"

def save_vector_store(chunks: List, embeddings) -> FAISS:
    """Create and save FAISS vector store from chunks."""
    try:
        os.makedirs(os.path.dirname(FAISS_INDEX_PATH), exist_ok=True)
        vectorstore = FAISS.from_documents(chunks, embeddings)
        vectorstore.save_local(FAISS_INDEX_PATH)
        logger.info(f"Saved FAISS index to {FAISS_INDEX_PATH}")
        return vectorstore
    except Exception as e:
        logger.error(f"Error saving vector store: {e}")
        raise

def load_vector_store(embeddings) -> FAISS:
    """Load FAISS vector store from disk."""
    try:
        if os.path.exists(FAISS_INDEX_PATH):
            vectorstore = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
            logger.info(f"Loaded FAISS index from {FAISS_INDEX_PATH}")
            return vectorstore
        else:
            logger.warning("FAISS index not found.")
            return None
    except Exception as e:
        logger.error(f"Error loading vector store: {e}")
        return None

def search_vector_store(query: str, vectorstore: FAISS, k: int = 3) -> List:
    """Search the vector store for relevant chunks."""
    try:
        results = vectorstore.similarity_search(query, k=k)
        return results
    except Exception as e:
        logger.error(f"Error searching vector store: {e}")
        return []
