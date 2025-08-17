# # app/routes/document_analysis.py
# from flask import Blueprint, jsonify, request
# from app.services.llm_service import LLMService
# from app.services.vector_store import VectorStoreService
# from app.models.followers import UserVectorStore
# from app.extensions import db
# from flask_cors import cross_origin
# import json
# import logging

# # Configure logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# document_analysis_bp = Blueprint('document_analysis', __name__)
# llm_service = LLMService()
# vector_store_service = VectorStoreService()

# @document_analysis_bp.route('/analyze-document/<username>', methods=['POST'])
# @cross_origin()
# def analyze_document(username):
#     try:
#         # Get document text from request
#         data = request.get_json()
#         if not data or 'document_text' not in data:
#             return jsonify({
#                 'success': False,
#                 'error': 'Missing document text in request'
#             }), 400

#         document_text = data['document_text']
#         logger.info(f"Analyzing document for user: {username}")
        
#         # Analyze document using LLM service
#         analysis_result = llm_service.analyze_document_for_keywords(document_text)
#         logger.info(f"Document analysis completed for user: {username}")
        
#         # Generate embeddings for all keywords and phrases
#         all_text = []
        
#         # Add primary keywords
#         all_text.extend(analysis_result.get('primary_keywords', []))
        
#         # Add semantic variations
#         all_text.extend(analysis_result.get('semantic_variations', []))
        
#         # Add professional terms
#         all_text.extend(analysis_result.get('professional_terms', []))
        
#         # Add contextual patterns
#         all_text.extend(analysis_result.get('contextual_patterns', []))
        
#         # Add example phrases
#         all_text.extend(analysis_result.get('example_phrases', []))
        
#         # Add hashtags
#         all_text.extend(analysis_result.get('hashtags', []))
        
#         # Add keywords from clusters
#         for cluster in analysis_result.get('keyword_clusters', {}).values():
#             all_text.extend(cluster)
        
#         # Add keywords from semantic categories
#         for category in analysis_result.get('semantic_categories', {}).values():
#             all_text.extend(category)
        
#         # Add keywords from inferred attributes
#         for attribute_keywords in analysis_result.get('inferred_attributes', {}).values():
#             all_text.extend(attribute_keywords)
        
#         # Filter out empty strings and duplicates to improve embedding quality
#         all_text = [text for text in all_text if text.strip()]
#         all_text = list(set(all_text))  # Remove duplicates
        
#         # Join all text items with newlines for vector store
#         combined_text = '\n'.join(all_text)
        
#         # Generate a consistent store name for this username to avoid creating multiple stores
#         store_name = f"{username}_document_analysis"
#         logger.info(f"Generating embeddings for {len(all_text)} items for user: {username}")
        
#         # Generate and store embeddings
#         vector_store_service.generate_embeddings(combined_text, store_name)
#         logger.info(f"Embeddings generated successfully for user: {username}")
        
#         # Update or create user vector store record
#         vector_store = UserVectorStore.query.filter_by(username=username).first()
#         if vector_store:
#             # Update existing record
#             vector_store.vector_store_name = store_name
#             logger.info(f"Updated existing vector store record for user: {username}")
#         else:
#             # Create new record if none exists
#             vector_store = UserVectorStore(
#                 username=username,
#                 vector_store_name=store_name
#             )
#             db.session.add(vector_store)
#             logger.info(f"Created new vector store record for user: {username}")
        
#         db.session.commit()
        
#         return jsonify({
#             'success': True,
#             'message': 'Document analyzed and embeddings generated successfully',
#             'analysis': analysis_result,
#             'vector_store_name': store_name,
#             'keywords_count': len(all_text)
#         })
        
#     except Exception as e:
#         db.session.rollback()
#         logger.error(f"Error analyzing document for user {username}: {str(e)}")
#         return jsonify({
#             'success': False,
#             'error': str(e)
#         }), 500