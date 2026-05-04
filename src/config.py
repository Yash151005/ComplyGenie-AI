"""
Configuration settings for BIS Standards Recommendation Engine
"""
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
EMBEDDING_MODEL: str = "text-embedding-3-small"
LLM_MODEL: str = "gpt-3.5-turbo"
TEMPERATURE: float = 0.3

# RAG Configuration
RETRIEVAL_TOP_K: int = 5
CHUNK_SIZE: int = 1000
CHUNK_OVERLAP: int = 200
SIMILARITY_THRESHOLD: float = 0.3

# Results Configuration
RECOMMENDATIONS_COUNT: int = 5
MIN_RECOMMENDATIONS: int = 3
CONFIDENCE_THRESHOLD: float = 0.5

# Path Configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
EMBEDDINGS_CACHE_DIR = os.path.join(DATA_DIR, "embeddings_cache")
PDF_DOCS_DIR = os.path.join(DATA_DIR, "bis_standards")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(EMBEDDINGS_CACHE_DIR, exist_ok=True)
os.makedirs(PDF_DOCS_DIR, exist_ok=True)

# Performance Configuration
MAX_RESPONSE_TIME: float = 5.0  # seconds
CACHE_ENABLED: bool = True
