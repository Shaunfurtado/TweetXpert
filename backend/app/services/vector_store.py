# app/services/vector_store.py
from langchain_community.vectorstores import FAISS
# from langchain_ollama import OllamaEmbeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pathlib import Path
import os
import numpy as np  # Add numpy import for random jitter calculation

class VectorStoreService:
    def __init__(self, persist_directory="vector_stores"):
        self.persist_directory = persist_directory
        # self.embeddings = OllamaEmbeddings(model="all-minilm:33m")
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        
        # Create persist directory if it doesn't exist
        if not os.path.exists(persist_directory):
            os.makedirs(persist_directory)
    
    def generate_embeddings(self, text_content, store_name):
        """Generate embeddings for text content and store in Faiss"""
        try:
            # Split text into chunks for better embedding representation
            text_chunks = self._split_text(text_content)
            
            # Create vector store from text chunks
            vector_store = FAISS.from_texts(
                texts=text_chunks,
                embedding=self.embeddings
            )
            
            # Save the vector store
            vector_store_path = os.path.join(self.persist_directory, store_name)
            vector_store.save_local(vector_store_path)
            
            return True
        except Exception as e:
            print(f"Error generating embeddings: {str(e)}")
            raise
    
    def _split_text(self, text_content, max_length=512):
        """Split text into smaller chunks for better embedding quality"""
        # If text already contains line breaks, use those as natural splits
        if '\n' in text_content:
            chunks = [chunk for chunk in text_content.split('\n') if chunk.strip()]
        else:
            # Otherwise split by approximate token length
            words = text_content.split()
            chunks = []
            current_chunk = []
            current_length = 0
            
            for word in words:
                current_length += len(word) + 1  # +1 for space
                current_chunk.append(word)
                
                if current_length >= max_length:
                    chunks.append(' '.join(current_chunk))
                    current_chunk = []
                    current_length = 0
            
            # Add the last chunk if it's not empty
            if current_chunk:
                chunks.append(' '.join(current_chunk))
        
        # Ensure we have at least one chunk
        if not chunks:
            chunks = [text_content]
            
        return chunks
    
    def load_vector_store(self, store_name, allow_dangerous_deserialization=True):
        """Load a vector store from disk"""
        try:
            # Use absolute path to avoid path resolution issues
            absolute_path = os.path.abspath(os.path.join(self.persist_directory, store_name))
            
            if not os.path.exists(absolute_path):
                raise FileNotFoundError(f"Vector store not found at {absolute_path}")
                
            return FAISS.load_local(
                folder_path=absolute_path,
                embeddings=self.embeddings,
                allow_dangerous_deserialization=allow_dangerous_deserialization
            )
        except Exception as e:
            print(f"Error loading vector store: {str(e)}")
            raise Exception(f"Error loading vector store: {str(e)}")
    
    def similarity_search(self, store_name, query, k=4):
        """Perform similarity search on a vector store"""
        try:
            vector_store = self.load_vector_store(store_name)
            results = vector_store.similarity_search(query, k=k)
            return results
        except Exception as e:
            print(f"Error performing similarity search: {str(e)}")
            raise
    
    def similarity_search_with_score(self, store_name, query, k=4):
        """Perform similarity search with scores on a vector store"""
        try:
            vector_store = self.load_vector_store(store_name)
            results = vector_store.similarity_search_with_score(query, k=k)
            return results
        except Exception as e:
            print(f"Error performing similarity search with score: {str(e)}")
            raise
            
    def similarity_search_by_vector(self, store_name, embedding, k=4):
        """Perform similarity search using a vector"""
        try:
            vector_store = self.load_vector_store(store_name)
            results = vector_store.similarity_search_by_vector(embedding, k=k)
            return results
        except Exception as e:
            print(f"Error performing similarity search by vector: {str(e)}")
            raise
            
    def similarity_search_by_vector_with_relevance_scores(self, store_name, embedding, k=4):
        """Perform similarity search using a vector and return relevance scores with improved distribution"""
        try:
            vector_store = self.load_vector_store(store_name)
            
            # Try to use the native method if available in the FAISS implementation
            try:
                # First try to use the native method if it exists
                if hasattr(vector_store, 'similarity_search_by_vector_with_relevance_scores'):
                    native_results = vector_store.similarity_search_by_vector_with_relevance_scores(embedding, k=k)
                    
                    # Apply post-processing to native results to improve score distribution
                    processed_results = []
                    scores = [score for _, score in native_results]
                    
                    # Only normalize if we have more than one result
                    if len(scores) > 1:
                        # Get min and max for normalization
                        min_score = min(scores)
                        max_score = max(scores)
                        score_range = max_score - min_score
                        
                        # Process each result
                        for doc, score in native_results:
                            if score_range > 0:
                                # Normalize to 0-1 range with a minimum baseline
                                normalized_score = 0.2 + 0.8 * ((score - min_score) / score_range)
                            else:
                                # If all scores are the same, use a reasonable default
                                normalized_score = 0.5
                                
                            # Apply mild transformation to spread out mid-range values
                            if 0.3 <= normalized_score <= 0.7:
                                normalized_score = 0.3 + (normalized_score - 0.3) * 1.25
                                
                            processed_results.append((doc, normalized_score))
                        return processed_results
                    return native_results
            except AttributeError:
                # If the method doesn't exist, we'll use our custom implementation
                pass
                
            # Custom implementation as fallback
            # First get documents using similarity_search_by_vector
            docs = vector_store.similarity_search_by_vector(embedding, k=k)
            
            # Then calculate scores for each document
            results = []
            raw_similarities = []
            
            # First pass: calculate all similarities
            for doc in docs:
                # Get the document embedding
                doc_embedding = self.embeddings.embed_query(doc.page_content)
                
                # Calculate cosine similarity
                similarity = self._calculate_cosine_similarity(embedding, doc_embedding)
                raw_similarities.append((doc, similarity))
            
            # Second pass: normalize and enhance distribution
            if len(raw_similarities) > 1:
                # Extract scores for normalization
                scores = [score for _, score in raw_similarities]
                min_score = min(scores)
                max_score = max(scores)
                score_range = max_score - min_score
                
                # Process each similarity score
                for doc, score in raw_similarities:
                    if score_range > 0:
                        # Normalize to 0-1 range with a minimum baseline
                        normalized_score = 0.2 + 0.8 * ((score - min_score) / score_range)
                    else:
                        # If all scores are the same, use a reasonable default
                        normalized_score = 0.5
                    
                    # Apply mild transformation to spread out mid-range values
                    if 0.3 <= normalized_score <= 0.7:
                        normalized_score = 0.3 + (normalized_score - 0.3) * 1.25
                    
                    # Add small random jitter to prevent clustering
                    jitter = np.random.uniform(-0.03, 0.03)
                    final_score = max(0.1, min(0.99, normalized_score + jitter))
                    
                    results.append((doc, final_score))
            else:
                # If only one result, use the raw similarity
                results = raw_similarities
                
            return results
        except Exception as e:
            print(f"Error performing similarity search by vector with scores: {str(e)}")
            # Return empty results instead of raising to provide more graceful degradation
            return []
            
    def _calculate_cosine_similarity(self, vec1, vec2):
        """Calculate cosine similarity between two vectors with improved normalization"""
        import numpy as np
        try:
            # Calculate dot product
            dot_product = np.dot(vec1, vec2)
            
            # Calculate magnitudes
            magnitude1 = np.linalg.norm(vec1)
            magnitude2 = np.linalg.norm(vec2)
            
            # Calculate cosine similarity
            similarity = dot_product / (magnitude1 * magnitude2)
            
            # Apply a mild sigmoid transformation to spread out mid-range values
            # This helps create more granularity in the similarity scores
            if 0.3 <= similarity <= 0.8:
                # Apply a gentler transformation to the middle range
                # This spreads out the most common similarity values
                adjusted = 0.3 + (similarity - 0.3) * 1.2
                similarity = adjusted
            
            # Ensure value is between 0 and 1
            return max(0.0, min(1.0, similarity))
        except Exception as e:
            print(f"Error calculating cosine similarity: {str(e)}")
            return 0.0