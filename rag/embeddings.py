import logging
from config.settings import HUGGING_KEY
from langchain_community.embeddings import HuggingFaceInferenceAPIEmbeddings

logger = logging.getLogger(__name__)

def get_embeddings():
    """
    Connects to Hugging Face's API to get text embeddings.
    We use BAAI/bge-large-en-v1.5 as it is a highly accurate open-source model.
    """
    try:
        return HuggingFaceInferenceAPIEmbeddings(
            api_key=HUGGING_KEY,
            model_name="BAAI/bge-large-en-v1.5"
        )
    except Exception as e:
        logger.error(f"Failed to load embeddings: {e}")
        raise

def get_single_embedding(text: str) -> list:
    """Gets the embedding vector for a single text query."""
    embeddings = get_embeddings()
    return embeddings.embed_query(text)
