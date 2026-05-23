import logging
from typing import List
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from config.settings import GROQ_API_KEY, MODEL_NAME

logger = logging.getLogger(__name__)

def retrieve(query: str, vectorstore: FAISS, k: int = 3) -> str:
    """Retrieve relevant context using MMR."""
    try:
        if vectorstore is None:
            return ""
            
        # Base retriever using Maximal Marginal Relevance (MMR) for diversity
        retriever = vectorstore.as_retriever(
            search_type="mmr", 
            search_kwargs={"k": k, "fetch_k": 10}
        )
        
        docs = retriever.invoke(query)
        context = "\n\n".join(doc.page_content for doc in docs)
        logger.info(f"Retrieved diverse context using MMR for query: '{query}'")
        return context
    except Exception as e:
        logger.error(f"Error retrieving context: {e}")
        return ""
