"""
ComplyGenie AI - BIS Standards Recommendation Engine
Package initialization
"""

__version__ = "1.0.0"
__author__ = "Team ComplyGenie"
__description__ = "RAG-powered BIS Standards Recommendation Engine for MSEs"

from src.rag_pipeline import RAGPipeline, DocumentProcessor, EmbeddingManager, RankingModule

__all__ = [
    "RAGPipeline",
    "DocumentProcessor", 
    "EmbeddingManager",
    "RankingModule",
]
