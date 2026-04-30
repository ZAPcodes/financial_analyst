"""
Vector Store — FAISS-based similarity search using Google Generative AI embeddings.
"""
import os
import numpy as np
from typing import Optional
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document


def build_vector_store(text_chunks: list[str], metadata: Optional[dict] = None) -> FAISS:
    """
    Build a FAISS vector store from a list of text chunks.
    Uses Google's text-embedding-004 model via LangChain.
    """
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        google_api_key=os.getenv("GEMINI_API_KEY"),
        max_retries=1,
    )

    docs = [
        Document(
            page_content=chunk,
            metadata={**(metadata or {}), "chunk_index": i}
        )
        for i, chunk in enumerate(text_chunks)
    ]

    vector_store = FAISS.from_documents(docs, embeddings)
    return vector_store


def similarity_search(vector_store: FAISS, query: str, k: int = 5) -> list[str]:
    """Return top-k relevant text chunks for a query."""
    results = vector_store.similarity_search(query, k=k)
    return [doc.page_content for doc in results]
