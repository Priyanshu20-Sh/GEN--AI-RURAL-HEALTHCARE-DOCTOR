import logging
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

def load_documents(file_path: str) -> List:
    """Load documents from a PDF file."""
    try:
        loader = PyPDFLoader(file_path)
        docs = loader.load()
        logger.info(f"Loaded {len(docs)} pages from {file_path}")
        return docs
    except Exception as e:
        logger.error(f"Error loading document {file_path}: {e}")
        return []

def split_text(docs: List, chunk_size: int = 500, chunk_overlap: int = 50) -> List:
    """Split documents into smaller chunks for RAG."""
    try:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        chunks = text_splitter.split_documents(docs)
        logger.info(f"Split documents into {len(chunks)} chunks")
        return chunks
    except Exception as e:
        logger.error(f"Error splitting text: {e}")
        return []
