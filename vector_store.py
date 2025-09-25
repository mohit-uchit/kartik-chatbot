import numpy as np
import faiss
from typing import List, Dict, Tuple, Optional
import os
from google import genai
from google.genai import types

class VectorStore:
    def __init__(self, embedding_dim: int = 768):
        """
        Initialize FAISS vector store
        
        Args:
            embedding_dim: Dimension of embeddings (Gemini text embeddings are 768)
        """
        self.embedding_dim = embedding_dim
        self.index = faiss.IndexFlatIP(embedding_dim)  # Inner product for cosine similarity
        self.documents = []
        self.embeddings = []
        
        # Initialize Gemini client
        # IMPORTANT: Using Gemini integration from blueprint:python_gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        self.gemini_client = genai.Client(api_key=api_key)
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using Gemini
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        try:
            # Use Gemini's text embedding model - corrected API format for new SDK
            response = self.gemini_client.models.embed_content(
                model="text-embedding-004",
                contents=text  # Simple string format for new SDK
            )
            # Extract the actual numeric values from the embedding response
            # New SDK returns response.embeddings (plural) with [0].values format
            if hasattr(response, 'embeddings') and response.embeddings:
                return response.embeddings[0].values
            else:
                raise ValueError("Unexpected embedding response format")
                
        except Exception as e:
            print(f"Error generating embedding with Gemini: {str(e)}")
            # Fallback to simple text hashing if Gemini embeddings fail
            # This is a basic approach for demonstration
            import hashlib
            text_hash = hashlib.md5(text.encode()).hexdigest()
            # Convert to numerical vector (simplified approach)
            vector = [float(ord(c)) / 255.0 for c in text_hash[:self.embedding_dim]]
            # Pad or truncate to match embedding_dim
            while len(vector) < self.embedding_dim:
                vector.append(0.0)
            return vector[:self.embedding_dim]
    
    def add_documents(self, documents: List[Dict]) -> None:
        """
        Add documents to vector store
        
        Args:
            documents: List of document dictionaries with content and metadata
        """
        if not documents:
            return
        
        try:
            # Generate embeddings for all documents
            texts = [doc["content"] for doc in documents]
            embeddings = []
            
            for text in texts:
                embedding = self.generate_embedding(text)
                embeddings.append(embedding)
            
            # Convert to numpy array and normalize for cosine similarity
            embeddings_array = np.array(embeddings, dtype=np.float32)
            faiss.normalize_L2(embeddings_array)
            
            # Add to FAISS index
            self.index.add(embeddings_array)
            
            # Store documents and embeddings
            self.documents.extend(documents)
            self.embeddings.extend(embeddings)
            
            print(f"Added {len(documents)} documents to vector store")
            
        except Exception as e:
            print(f"Error adding documents to vector store: {str(e)}")
            raise
    
    def similarity_search(self, query: str, k: int = 5, source_filter: Optional[str] = None) -> List[Tuple[Dict, float]]:
        """
        Search for similar documents
        
        Args:
            query: Query text
            k: Number of results to return
            source_filter: Filter by source type (NEC, Wattmonk, etc.)
            
        Returns:
            List of tuples (document, similarity_score)
        """
        if self.index.ntotal == 0:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)
            query_vector = np.array([query_embedding], dtype=np.float32)
            faiss.normalize_L2(query_vector)
            
            # Search in FAISS index
            scores, indices = self.index.search(query_vector, min(k * 2, self.index.ntotal))
            
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx >= 0 and idx < len(self.documents):
                    doc = self.documents[idx]
                    
                    # Apply source filter if specified
                    if source_filter:
                        if doc["metadata"].get("source_type", "").lower() != source_filter.lower():
                            continue
                    
                    results.append((doc, float(score)))
                    
                    if len(results) >= k:
                        break
            
            return results
            
        except Exception as e:
            print(f"Error during similarity search: {str(e)}")
            return []
    
    def get_stats(self) -> Dict:
        """
        Get statistics about the vector store
        
        Returns:
            Dictionary with statistics
        """
        stats = {
            "total_chunks": len(self.documents),
            "nec_chunks": 0,
            "wattmonk_chunks": 0,
            "other_chunks": 0
        }
        
        for doc in self.documents:
            source_type = doc["metadata"].get("source_type", "").lower()
            if "nec" in source_type:
                stats["nec_chunks"] += 1
            elif "wattmonk" in source_type:
                stats["wattmonk_chunks"] += 1
            else:
                stats["other_chunks"] += 1
        
        return stats
    
    def clear(self) -> None:
        """Clear all documents and reset the index"""
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        self.documents = []
        self.embeddings = []
        print("Vector store cleared")
