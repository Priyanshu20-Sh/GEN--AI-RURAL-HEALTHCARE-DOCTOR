import sys
import logging
from core.orchestrator import run
from database.db_connector import init_db
from rag.rag_pipeline import build_knowledge_base

logging.basicConfig(level=logging.ERROR)

def test():
    print("Init DB...")
    init_db()
    print("Build Knowledge Base...")
    build_knowledge_base()
    
    print("Running orchestrator...")
    res = run("I have a fever and cough.")
    print("Output:", res)

if __name__ == "__main__":
    test()
