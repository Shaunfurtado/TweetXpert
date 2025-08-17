# # app/services/profile_matching.py
# from app.models.followers import ProfileEmbedding, ProfileCompatibility, Follower, UserVectorStore
# from app.services.vector_store import VectorStoreService
# from app.extensions import db
# # from langchain_ollama import OllamaEmbeddings
# from langchain_google_genai import GoogleGenerativeAIEmbeddings
# import numpy as np
# import json
# import logging
# import re
# from collections import Counter
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity

# # Configure logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# class ProfileMatchingService:
#     def __init__(self):
#         # self.embeddings = OllamaEmbeddings(model="all-minilm:33m")
#         self.embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
#         self.vector_store_service = VectorStoreService()
#         self.tfidf_vectorizer = TfidfVectorizer(stop_words='english')
    
#     def generate_profile_embedding(self, username, bio):
#         """Generate embeddings for a profile's bio"""
#         try:
#             # Check if we already have an embedding for this username
#             existing_embedding = ProfileEmbedding.query.filter_by(username=username).first()
            
#             # Generate embedding - use a default placeholder for empty bios
#             # This ensures we can still generate embeddings for profiles without bios
#             embedding_text = bio if bio.strip() else f"Profile {username} with no bio"
#             embedding_vector = self.embeddings.embed_query(embedding_text)
            
#             if existing_embedding:
#                 # Update existing record
#                 existing_embedding.bio = bio
#                 existing_embedding.embedding = json.dumps(embedding_vector)
#             else:
#                 # Store in database as new record
#                 profile_embedding = ProfileEmbedding(
#                     username=username,
#                     bio=bio,
#                     embedding=json.dumps(embedding_vector)
#                 )
#                 db.session.add(profile_embedding)
            
#             db.session.commit()
            
#             return embedding_vector
#         except Exception as e:
#             db.session.rollback()
#             logger.error(f"Error generating profile embedding: {str(e)}")
#             raise
    
#     def extract_keywords(self, text):
#         """Extract keywords from text for keyword-based matching"""
#         # Remove URLs, mentions, and special characters
#         text = re.sub(r'http\S+|www\S+|@\w+|[^\w\s]', '', text.lower())
        
#         # Split into words and remove common stop words
#         stop_words = {'the', 'and', 'is', 'in', 'to', 'a', 'of', 'for', 'with', 'on', 'at', 'from', 'by'}
#         words = [word for word in text.split() if word not in stop_words and len(word) > 2]
        
#         # Count word frequencies
#         word_counts = Counter(words)
        
#         # Return the most common words as keywords
#         return [word for word, count in word_counts.most_common(10)]
    
#     def calculate_keyword_similarity(self, bio1, bio2):
#         """Calculate similarity based on keyword overlap"""
#         keywords1 = set(self.extract_keywords(bio1))
#         keywords2 = set(self.extract_keywords(bio2))
        
#         if not keywords1 or not keywords2:
#             return 0.0
        
#         # Jaccard similarity: intersection over union
#         intersection = len(keywords1.intersection(keywords2))
#         union = len(keywords1.union(keywords2))
        
#         return intersection / union if union > 0 else 0.0
    
#     def calculate_tfidf_similarity(self, bio1, bio2):
#         """Calculate similarity using TF-IDF vectors"""
#         try:
#             if not bio1 or not bio2:
#                 return 0.0
                
#             # Create TF-IDF matrix
#             tfidf_matrix = self.tfidf_vectorizer.fit_transform([bio1, bio2])
            
#             # Calculate cosine similarity
#             similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
#             return max(0.0, min(1.0, similarity))  # Ensure value is between 0 and 1
#         except Exception as e:
#             logger.error(f"Error calculating TF-IDF similarity: {str(e)}")
#             return 0.0
    
#     def calculate_bio_similarity(self, vector_store_name, profile_embedding, profile_bio):
#         """Calculate similarity between profile bio and vector store content using hybrid approach"""
#         try:
#             # Get the vector store with safe deserialization enabled
#             vector_store = self.vector_store_service.load_vector_store(
#                 vector_store_name,
#                 allow_dangerous_deserialization=True
#             )
            
#             # Ensure we have valid inputs
#             if not profile_embedding or not profile_bio:
#                 logger.warning("Missing profile embedding or bio")
#                 return 0.0
            
#             # 1. Vector-based similarity (semantic similarity)
#             vector_similarity = 0.0
#             try:
#                 # First try with similarity_search_by_vector_with_relevance_scores
#                 results = vector_store.similarity_search_by_vector_with_relevance_scores(
#                     profile_embedding,
#                     k=5  # Get multiple comparison points
#                 )
                
#                 # Extract scores and calculate weighted average
#                 if results:
#                     # Results format is [(document, score), ...]
#                     # Note: FAISS returns similarity scores where higher is better
#                     scores = [score for _, score in results]
#                     documents = [doc.page_content for doc, _ in results]
                    
#                     # Normalize scores to 0-1 range
#                     min_score = min(scores)
#                     max_score = max(scores)
#                     score_range = max_score - min_score
#                     if score_range > 0:
#                         normalized_scores = [(s - min_score) / score_range for s in scores]
#                     else:
#                         normalized_scores = [1.0 if s > 0 else 0.0 for s in scores]
                    
#                     # Calculate weighted average based on position (higher weight for higher ranked results)
#                     weights = [1.0, 0.8, 0.6, 0.4, 0.2][:len(normalized_scores)]
#                     vector_similarity = sum(s * w for s, w in zip(normalized_scores, weights)) / sum(weights)
                    
#                     # 2. Calculate keyword-based similarity with each document
#                     keyword_similarities = []
#                     for doc in documents:
#                         if doc.strip():  # Only process non-empty documents
#                             keyword_sim = self.calculate_keyword_similarity(profile_bio, doc)
#                             if keyword_sim > 0:  # Only include non-zero similarities
#                                 keyword_similarities.append(keyword_sim)
                    
#                     # Average keyword similarity
#                     keyword_similarity = sum(keyword_similarities) / len(keyword_similarities) if keyword_similarities else 0.0
                    
#                     # 3. Calculate TF-IDF similarity with each document
#                     tfidf_similarities = []
#                     for doc in documents:
#                         if doc.strip():  # Only process non-empty documents
#                             tfidf_sim = self.calculate_tfidf_similarity(profile_bio, doc)
#                             if tfidf_sim > 0:  # Only include non-zero similarities
#                                 tfidf_similarities.append(tfidf_sim)
                    
#                     # Average TF-IDF similarity
#                     tfidf_similarity = sum(tfidf_similarities) / len(tfidf_similarities) if tfidf_similarities else 0.0
                    
#                     # Apply sigmoid transformation to emphasize stronger matches
#                     vector_similarity = 1.0 / (1.0 + np.exp(-10 * (vector_similarity - 0.5)))
                    
#                     # Apply non-linear transformations to emphasize differences
#                     vector_similarity = np.tanh(1.5 * vector_similarity)  # Steeper curve for semantic similarity
#                     keyword_similarity = np.power(keyword_similarity, 0.7)  # Less aggressive curve for keywords
#                     tfidf_similarity = np.power(tfidf_similarity, 0.8)  # Moderate curve for TF-IDF
                    
#                     # Dynamic weighting based on confidence scores
#                     total_weight = 0
#                     weighted_sum = 0
                    
#                     # Vector similarity weight increases with higher scores
#                     vector_weight = 0.5 + (0.2 * vector_similarity)
#                     weighted_sum += vector_similarity * vector_weight
#                     total_weight += vector_weight
                    
#                     # Keyword similarity gets more weight when it's high
#                     keyword_weight = 0.2 + (0.1 * keyword_similarity)
#                     weighted_sum += keyword_similarity * keyword_weight
#                     total_weight += keyword_weight
                    
#                     # TF-IDF similarity gets more weight when it's high
#                     tfidf_weight = 0.2 + (0.1 * tfidf_similarity)
#                     weighted_sum += tfidf_similarity * tfidf_weight
#                     total_weight += tfidf_weight
                    
#                     # Normalize the final score
#                     combined_similarity = weighted_sum / total_weight
                    
#                     # Apply final smoothing to ensure more granular distribution
#                     final_similarity = 0.05 + (0.95 * combined_similarity)  # Ensures range from 5% to 100%
                    
#                     logger.info(f"Similarity scores - Vector: {vector_similarity:.4f}, Keyword: {keyword_similarity:.4f}, TF-IDF: {tfidf_similarity:.4f}, Final: {final_similarity:.4f}")
#                     return final_similarity
                    
#             except AttributeError as ae:
#                 logger.warning(f"Attribute error in vector similarity calculation: {str(ae)}")
#                 # Fallback to regular similarity search if the method is not available
#                 logger.info(f"Falling back to regular similarity search for {vector_store_name}")
#                 try:
#                     results = vector_store.similarity_search_by_vector(
#                         profile_embedding,
#                         k=3
#                     )
                    
#                     if results:
#                         documents = [doc.page_content for doc in results]
                        
#                         # Calculate direct embedding similarity
#                         doc_embeddings = []
#                         for doc in documents:
#                             try:
#                                 doc_embedding = self.embeddings.embed_query(doc)
#                                 doc_embeddings.append(doc_embedding)
#                             except Exception as e:
#                                 logger.error(f"Error generating document embedding: {str(e)}")
#                                 continue
                        
#                         # Calculate cosine similarities with profile embedding
#                         similarities = []
#                         for doc_embedding in doc_embeddings:
#                             try:
#                                 similarity = np.dot(profile_embedding, doc_embedding) / \
#                                             (np.linalg.norm(profile_embedding) * np.linalg.norm(doc_embedding))
#                                 similarities.append(max(0.0, min(1.0, similarity)))
#                             except Exception as e:
#                                 logger.error(f"Error calculating cosine similarity: {str(e)}")
#                                 continue
                        
#                         # Calculate average similarity
#                         vector_similarity = sum(similarities) / len(similarities) if similarities else 0.0
                        
#                         # Calculate keyword and TF-IDF similarities
#                         keyword_similarities = []
#                         tfidf_similarities = []
#                         for doc in documents:
#                             if doc.strip():
#                                 keyword_sim = self.calculate_keyword_similarity(profile_bio, doc)
#                                 tfidf_sim = self.calculate_tfidf_similarity(profile_bio, doc)
#                                 if keyword_sim > 0:
#                                     keyword_similarities.append(keyword_sim)
#                                 if tfidf_sim > 0:
#                                     tfidf_similarities.append(tfidf_sim)
                        
#                         keyword_similarity = sum(keyword_similarities) / len(keyword_similarities) if keyword_similarities else 0.0
#                         tfidf_similarity = sum(tfidf_similarities) / len(tfidf_similarities) if tfidf_similarities else 0.0
                        
#                         # Apply sigmoid transformation to vector similarity
#                         vector_similarity = 1.0 / (1.0 + np.exp(-10 * (vector_similarity - 0.5)))
                        
#                         # Combine all similarity scores with adjusted weights for fallback method
#                         combined_similarity = (0.4 * vector_similarity) + (0.3 * keyword_similarity) + (0.3 * tfidf_similarity)
                        
#                         logger.info(f"Fallback similarity scores - Vector: {vector_similarity:.4f}, Keyword: {keyword_similarity:.4f}, TF-IDF: {tfidf_similarity:.4f}")
#                         return max(0.01, combined_similarity)  # Ensure minimum similarity is not zero
#                 except Exception as e:
#                     logger.error(f"Error in fallback similarity calculation: {str(e)}")
            
#             # If we reach here, both primary and fallback methods failed
#             # Calculate a basic similarity score using just keywords and TF-IDF
#             try:
#                 keyword_sim = self.calculate_keyword_similarity(profile_bio, profile_bio)  # Compare with itself as baseline
#                 tfidf_sim = self.calculate_tfidf_similarity(profile_bio, profile_bio)  # Compare with itself as baseline
#                 basic_similarity = 0.5 * (keyword_sim + tfidf_sim)  # Equal weights for basic comparison
#                 return max(0.01, basic_similarity * 0.5)  # Scale down the similarity since it's a fallback
#             except Exception as e:
#                 logger.error(f"Error in basic similarity calculation: {str(e)}")
#                 return 0.01  # Return minimum similarity as last resort
                
#         except FileNotFoundError as e:
#             logger.error(f"Vector store not found: {str(e)}")
#             return 0.01  # Return minimum similarity instead of 0
#         except Exception as e:
#             logger.error(f"Error calculating bio similarity: {str(e)}")
#             return 0.01  # Return minimum similarity instead of 0
    
#     def calculate_following_similarity(self, user_following_embeddings, profile_embedding, user_following_bios=None, profile_bio=None):
#         """Calculate similarity between profile and user's followings using hybrid approach"""
#         try:
#             if not user_following_embeddings:
#                 return 0.0
            
#             # Vector-based similarities (semantic similarity)
#             vector_similarities = []
#             for following_embedding in user_following_embeddings:
#                 # Ensure vectors have the same dimension
#                 if len(following_embedding) != len(profile_embedding):
#                     logger.warning(f"Embedding dimension mismatch: {len(following_embedding)} vs {len(profile_embedding)}")
#                     continue
                    
#                 # Calculate cosine similarity
#                 try:
#                     similarity = np.dot(following_embedding, profile_embedding) / \
#                                 (np.linalg.norm(following_embedding) * np.linalg.norm(profile_embedding))
#                     # Ensure similarity is in valid range
#                     similarity = max(0.0, min(1.0, similarity))
#                     vector_similarities.append(similarity)
#                 except Exception as e:
#                     logger.error(f"Error calculating individual similarity: {str(e)}")
#                     continue
            
#             # Calculate keyword and TF-IDF similarities if bios are provided
#             keyword_similarities = []
#             tfidf_similarities = []
            
#             if user_following_bios and profile_bio:
#                 for following_bio in user_following_bios:
#                     if following_bio:
#                         # Keyword similarity
#                         keyword_sim = self.calculate_keyword_similarity(following_bio, profile_bio)
#                         keyword_similarities.append(keyword_sim)
                        
#                         # TF-IDF similarity
#                         tfidf_sim = self.calculate_tfidf_similarity(following_bio, profile_bio)
#                         tfidf_similarities.append(tfidf_sim)
            
#             # Calculate average similarities
#             avg_vector_similarity = sum(vector_similarities) / len(vector_similarities) if vector_similarities else 0.0
#             avg_keyword_similarity = sum(keyword_similarities) / len(keyword_similarities) if keyword_similarities else 0.0
#             avg_tfidf_similarity = sum(tfidf_similarities) / len(tfidf_similarities) if tfidf_similarities else 0.0
            
#             # Apply a sigmoid-like function to emphasize higher similarities for vector similarity
#             enhanced_vector_similarity = 1.0 / (1.0 + np.exp(-10 * (avg_vector_similarity - 0.5)))
            
#             # Combine all similarity scores
#             if keyword_similarities and tfidf_similarities:
#                 # If we have all three types of similarities
#                 combined_similarity = (0.6 * enhanced_vector_similarity) + (0.2 * avg_keyword_similarity) + (0.2 * avg_tfidf_similarity)
#                 logger.info(f"Following similarity scores - Vector: {enhanced_vector_similarity:.4f}, Keyword: {avg_keyword_similarity:.4f}, TF-IDF: {avg_tfidf_similarity:.4f}")
#             else:
#                 # If we only have vector similarity
#                 combined_similarity = enhanced_vector_similarity
#                 logger.info(f"Following similarity score (vector only): {enhanced_vector_similarity:.4f}")
            
#             return combined_similarity
#         except Exception as e:
#             logger.error(f"Error calculating following similarity: {str(e)}")
#             return 0.0
    
#     def apply_feedback_adjustment(self, compatibility_score, username, profile_username):
#         """Apply feedback adjustment to compatibility score based on user interaction history"""
#         # This is a placeholder for a more sophisticated feedback mechanism
#         # In a real implementation, this would consider user interactions, clicks, etc.
#         return compatibility_score
    
#     def analyze_profile_compatibility(self, username, profile_username, bio):
#         """Analyze compatibility between a profile and user's interests using multi-step hybrid approach"""
#         try:
#             # Get user's vector store
#             vector_store = UserVectorStore.query.filter_by(username=username).first()
#             if not vector_store:
#                 raise ValueError(f"No vector store found for username: {username}")
            
#             # Delete any existing compatibility record for this profile
#             existing_compatibility = ProfileCompatibility.query.filter_by(
#                 username=username, 
#                 profile_username=profile_username
#             ).first()
#             if existing_compatibility:
#                 db.session.delete(existing_compatibility)
#                 db.session.commit()
            
#             # Generate embedding for profile bio
#             profile_embedding = self.generate_profile_embedding(profile_username, bio)
            
#             # Calculate bio similarity using hybrid approach
#             bio_similarity = self.calculate_bio_similarity(
#                 vector_store.vector_store_name,
#                 profile_embedding,
#                 bio
#             )
#             logger.info(f"Bio similarity for {profile_username}: {bio_similarity}")
            
#             # Get user's followings and their embeddings
#             following_embeddings = []
#             following_bios = []
#             followers = Follower.query.filter_by(username=username).order_by(Follower.timestamp.desc()).first()
#             if followers:
#                 followers_data = followers.get_followers_data()
#                 for follower in followers_data:
#                     follower_bio = follower.get('bio', '')
#                     if follower_bio:
#                         try:
#                             # Generate embedding for follower's bio
#                             follower_embedding = self.embeddings.embed_query(follower_bio)
#                             following_embeddings.append(follower_embedding)
#                             following_bios.append(follower_bio)
#                         except Exception as e:
#                             logger.error(f"Error generating follower embedding: {str(e)}")
#                             continue
            
#             # Calculate following similarity
#             following_similarity = self.calculate_following_similarity(
#                 following_embeddings,
#                 profile_embedding
#             )
#             logger.info(f"Following similarity for {profile_username}: {following_similarity}")
            
#             # Calculate overall compatibility score with adjusted weights
#             compatibility_score = (0.8 * bio_similarity) + (0.2 * following_similarity)
            
#             # Apply transformations to spread out scores
#             compatibility_score = compatibility_score ** 1.5
#             compatibility_score = 1.0 / (1.0 + np.exp(-10 * (compatibility_score - 0.5)))
#             compatibility_score = max(0.01, min(0.99, compatibility_score))
            
#             # Apply feedback adjustment
#             compatibility_score = self.apply_feedback_adjustment(compatibility_score, username, profile_username)
            
#             logger.info(f"Final compatibility score for {profile_username}: {compatibility_score}")
            
#             # Create new compatibility record
#             compatibility = ProfileCompatibility(
#                 username=username,
#                 profile_username=profile_username,
#                 compatibility_score=compatibility_score,
#                 bio_similarity=bio_similarity,
#                 following_similarity=following_similarity
#             )
#             db.session.add(compatibility)
#             db.session.commit()
            
#             return compatibility.to_dict()
#         except Exception as e:
#             db.session.rollback()
#             logger.error(f"Error analyzing profile compatibility: {str(e)}")
#             raise
    
#     def get_ranked_profiles(self, username):
#         """Get ranked list of profiles based on compatibility scores"""
#         try:
#             compatibilities = ProfileCompatibility.query\
#                 .filter_by(username=username)\
#                 .order_by(ProfileCompatibility.compatibility_score.desc())\
#                 .all()
            
#             return [comp.to_dict() for comp in compatibilities]
#         except Exception as e:
#             logger.error(f"Error getting ranked profiles: {str(e)}")
#             raise