import logging
from duckduckgo_search import DDGS

logger = logging.getLogger(__name__)

def search_web(query: str, max_results: int = 3) -> str:
    """Uses DuckDuckGo to find recent medical information."""
    try:
        results = []
        with DDGS() as ddgs:
            ddgs_generator = ddgs.text(query, max_results=max_results)
            for r in ddgs_generator:
                results.append(f"- {r.get('title')}: {r.get('body')}")
        
        if not results:
            return "No recent context found on the web."
            
        logger.info(f"Web search completed for: '{query}'")
        return "\n".join(results)
    except Exception as e:
        logger.error(f"Error in web search: {e}")
        return "Failed to retrieve web context."
