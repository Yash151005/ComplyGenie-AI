"""
RAG Pipeline Module for BIS Standards Recommendation
Handles document processing, embeddings, retrieval, and LLM ranking
"""
import os
import json
import time
import hashlib
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import pickle

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
import faiss
import numpy as np
from openai import OpenAI

from src.config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    RETRIEVAL_TOP_K,
    EMBEDDINGS_CACHE_DIR,
    RECOMMENDATIONS_COUNT,
    LLM_MODEL,
    TEMPERATURE,
    OPENAI_API_KEY,
)


@dataclass
class RecommendationResult:
    """Data class for recommendation results"""
    standard_code: str
    standard_title: str
    relevance_score: float
    rationale: str
    confidence: float


class DocumentProcessor:
    """Process and chunk BIS standard documents"""

    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
        )

    def process_text(self, text: str, metadata: Dict = None) -> List[Document]:
        """Process raw text into chunks with metadata"""
        if metadata is None:
            metadata = {}

        chunks = self.text_splitter.split_text(text)
        documents = [
            Document(page_content=chunk, metadata={**metadata, "chunk_index": i})
            for i, chunk in enumerate(chunks)
        ]
        return documents

    def process_documents(self, documents_dict: Dict[str, str]) -> List[Document]:
        """Process multiple documents"""
        all_documents = []
        for doc_id, content in documents_dict.items():
            docs = self.process_text(content, metadata={"source": doc_id})
            all_documents.extend(docs)
        return all_documents


class EmbeddingManager:
    """Manage embeddings and vector database"""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.embeddings = HuggingFaceEmbeddings(model_name=model_name)
        self.vector_store = None
        self.documents = None
        self.index = None

    def create_embeddings(self, documents: List[Document]) -> np.ndarray:
        """Create embeddings for documents"""
        texts = [doc.page_content for doc in documents]
        embeddings = self.embeddings.embed_documents(texts)
        return np.array(embeddings).astype("float32")

    def build_faiss_index(self, embeddings: np.ndarray) -> faiss.IndexFlatL2:
        """Build FAISS index for efficient retrieval"""
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings)
        return index

    def save_index(self, filepath: str):
        """Save FAISS index to disk"""
        faiss.write_index(self.index, filepath)

    def load_index(self, filepath: str):
        """Load FAISS index from disk"""
        self.index = faiss.read_index(filepath)

    def retrieve(
        self, query: str, k: int = RETRIEVAL_TOP_K
    ) -> Tuple[List[Document], np.ndarray]:
        """Retrieve top-k documents for query"""
        query_embedding = self.embeddings.embed_query(query)
        query_embedding = np.array([query_embedding]).astype("float32")

        distances, indices = self.index.search(query_embedding, k)
        retrieved_docs = [self.documents[i] for i in indices[0] if i < len(self.documents)]
        scores = 1 / (1 + distances[0])  # Convert distances to similarity scores

        return retrieved_docs, scores


class RankingModule:
    """Rank and filter recommendations using LLM"""

    def __init__(self, api_key: str = OPENAI_API_KEY):
        self.client = OpenAI(api_key=api_key)
        self.model = LLM_MODEL
        self.temperature = TEMPERATURE

    def extract_standard_info(self, text: str) -> Optional[Tuple[str, str]]:
        """Extract standard code and title from text"""
        lines = text.strip().split("\n")
        for line in lines:
            if "IS " in line or "ISI " in line:
                parts = line.split(":")
                if len(parts) >= 2:
                    return parts[0].strip(), parts[1].strip()
        return None

    def rank_and_filter(
        self, query: str, retrieved_docs: List[Document], scores: np.ndarray, top_k: int = RECOMMENDATIONS_COUNT
    ) -> List[RecommendationResult]:
        """Use LLM to rank and filter recommendations"""
        try:
            context = "\n\n".join(
                [f"Document {i}: {doc.page_content}" for i, doc in enumerate(retrieved_docs[:10])]
            )

            prompt = f"""You are an expert in Bureau of Indian Standards (BIS) for Building Materials.
            
User Query: {query}

Retrieved Documents:
{context}

Task: Based on the retrieved documents and user query, provide the top {top_k} most relevant BIS standards.

For each recommendation, provide:
1. Standard Code (e.g., IS 3956:2021)
2. Standard Title
3. Relevance Score (0-100)
4. Rationale (why this standard is relevant)

Format your response as a JSON array:
[
  {{
    "standard_code": "IS XXXX:YYYY",
    "standard_title": "...",
    "relevance_score": 85,
    "rationale": "..."
  }}
]

Only include standards mentioned in the retrieved documents. Do not hallucinate standards."""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=1000,
            )

            response_text = response.choices[0].message.content
            json_start = response_text.find("[")
            json_end = response_text.rfind("]") + 1
            json_str = response_text[json_start:json_end]

            recommendations_data = json.loads(json_str)
            recommendations = []

            for item in recommendations_data[:top_k]:
                rec = RecommendationResult(
                    standard_code=item.get("standard_code", ""),
                    standard_title=item.get("standard_title", ""),
                    relevance_score=item.get("relevance_score", 0) / 100.0,
                    rationale=item.get("rationale", ""),
                    confidence=min(1.0, item.get("relevance_score", 0) / 100.0),
                )
                recommendations.append(rec)

            return recommendations

        except Exception as e:
            print(f"Error in ranking: {str(e)}")
            return []


class RAGPipeline:
    """End-to-end RAG pipeline"""

    def __init__(self):
        self.doc_processor = DocumentProcessor()
        self.embedding_manager = EmbeddingManager()
        self.ranking_module = RankingModule()
        self.is_initialized = False

    def initialize(self, documents_dict: Dict[str, str]):
        """Initialize pipeline with documents"""
        print("Processing documents...")
        documents = self.doc_processor.process_documents(documents_dict)
        self.embedding_manager.documents = documents

        print("Creating embeddings...")
        embeddings = self.embedding_manager.create_embeddings(documents)

        print("Building FAISS index...")
        self.embedding_manager.index = self.embedding_manager.build_faiss_index(embeddings)
        self.is_initialized = True
        print("RAG Pipeline initialized successfully!")

    def process_query(self, query: str, top_k: int = RECOMMENDATIONS_COUNT) -> Tuple[List[RecommendationResult], float]:
        """Process query through RAG pipeline"""
        if not self.is_initialized:
            raise ValueError("Pipeline not initialized. Call initialize() first.")

        start_time = time.time()

        # Retrieve
        retrieved_docs, scores = self.embedding_manager.retrieve(query, k=RETRIEVAL_TOP_K)

        # Rank and Filter
        recommendations = self.ranking_module.rank_and_filter(query, retrieved_docs, scores, top_k)

        latency = time.time() - start_time
        return recommendations, latency
