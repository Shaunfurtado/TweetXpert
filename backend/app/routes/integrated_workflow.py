# app/routes/integrated_workflow.py
from flask import Blueprint, jsonify, request
from app.services.llm_service import LLMService
from app.services.vector_store import VectorStoreService
from app.services.profile_matching import ProfileMatchingService
from app.models.followers import UserVectorStore, Follower, DocumentAnalysis
from app.models.content import Profile
from app.extensions import db
from flask_cors import cross_origin
from flask_login import login_required, current_user
from app.models.user import UserData
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

integrated_workflow_bp = Blueprint('integrated_workflow', __name__)
llm_service = LLMService()
vector_store_service = VectorStoreService()
profile_matching_service = ProfileMatchingService()

@integrated_workflow_bp.route('/integrated-analysis', methods=['POST'])
@cross_origin()
@login_required
def integrated_analysis():
    # Check if user has enough credits (30 credits for integrated analysis)
    REQUIRED_CREDITS = 30
    
    if not current_user.user_data or not current_user.user_data.deduct_credits(REQUIRED_CREDITS):
        return jsonify({
            'success': False,
            'error': 'Insufficient credits. This action requires 30 credits.'
        }), 403
    try:
        # Get document text from request
        data = request.get_json()
        if not data or 'document_text' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing document text in request'
            }), 400

        document_text = data['document_text']
        
        # Get the Twitter username from the Profile model
        profile = Profile.query.filter_by(user_id=current_user.id).first()
        if not profile or not profile.twitter_username:
            return jsonify({
                'success': False,
                'error': 'No profile with Twitter username found'
            }), 404
            
        username = profile.twitter_username
        logger.info(f"Starting integrated analysis for user: {username}")
        
        # Step 1: Document Analysis
        logger.info(f"Step 1: Analyzing document for user: {username}")
        analysis_result = llm_service.analyze_document_for_keywords(document_text)
        logger.info(f"Document analysis completed for user: {username}")
        
        # Generate embeddings for all keywords and phrases
        all_text = []
        
        # Add primary keywords
        all_text.extend(analysis_result.get('primary_keywords', []))
        
        # Add semantic variations
        all_text.extend(analysis_result.get('semantic_variations', []))
        
        # Add professional terms
        all_text.extend(analysis_result.get('professional_terms', []))
        
        # Add contextual patterns
        all_text.extend(analysis_result.get('contextual_patterns', []))
        
        # Add example phrases
        all_text.extend(analysis_result.get('example_phrases', []))
        
        # Add hashtags
        all_text.extend(analysis_result.get('hashtags', []))
        
        # Add keywords from clusters
        for cluster in analysis_result.get('keyword_clusters', {}).values():
            all_text.extend(cluster)
        
        # Add keywords from semantic categories
        for category in analysis_result.get('semantic_categories', {}).values():
            all_text.extend(category)
        
        # Add keywords from inferred attributes
        for attribute_keywords in analysis_result.get('inferred_attributes', {}).values():
            all_text.extend(attribute_keywords)
        
        # Filter out empty strings and duplicates to improve embedding quality
        all_text = [text for text in all_text if text.strip()]
        all_text = list(set(all_text))  # Remove duplicates
        
        # Join all text items with newlines for vector store
        combined_text = '\n'.join(all_text)
        
        # Generate a consistent store name for this username to avoid creating multiple stores
        store_name = f"{username}_document_analysis"
        logger.info(f"Generating embeddings for {len(all_text)} items for user: {username}")
        
        # Generate and store embeddings
        vector_store_service.generate_embeddings(combined_text, store_name)
        logger.info(f"Embeddings generated successfully for user: {username}")
        
        # Update or create user vector store record
        vector_store = UserVectorStore.query.filter_by(username=username, user_id=current_user.id).first()
        if vector_store:
            # Update existing record
            vector_store.vector_store_name = store_name
            logger.info(f"Updated existing vector store record for user: {username}")
        else:
            # Create new record if none exists
            vector_store = UserVectorStore(
                user_id=current_user.id,
                username=username,
                vector_store_name=store_name
            )
            db.session.add(vector_store)
            logger.info(f"Created new vector store record for user: {username}")
        
        # Save document analysis to database
        # First check if there's an existing analysis for this user
        existing_analysis = DocumentAnalysis.query.filter_by(username=username, user_id=current_user.id).first()
        if existing_analysis:
            # Update existing record
            existing_analysis.document_text = document_text
            existing_analysis.analysis_result = json.dumps(analysis_result)
            existing_analysis.keywords_count = len(all_text)
            existing_analysis.vector_store_name = store_name
            logger.info(f"Updated existing document analysis for user: {username}")
        else:
            # Create new document analysis record
            document_analysis = DocumentAnalysis(
                user_id=current_user.id,
                username=username,
                document_text=document_text,
                analysis_result=json.dumps(analysis_result),
                keywords_count=len(all_text),
                vector_store_name=store_name
            )
            db.session.add(document_analysis)
            logger.info(f"Created new document analysis record for user: {username}")
        
        db.session.commit()
        
        # Step 2: Profile Matching
        logger.info(f"Step 2: Analyzing followers for user: {username}")
        
        # Get followers for the username and current user
        followers = Follower.query.filter_by(username=username, user_id=current_user.id).order_by(Follower.timestamp.desc()).first()
        if not followers:
            return jsonify({
                'success': True,
                'message': 'Document analyzed successfully but no followers found for profile matching',
                'analysis': analysis_result,
                'vector_store_name': store_name,
                'keywords_count': len(all_text),
                'ranked_profiles': []
            })
        
        # Get followers data
        followers_data = followers.get_followers_data()
        
        # Process each follower
        results = []
        processed_count = 0
        
        for follower in followers_data:
            try:
                # Extract bio from follower data
                bio = follower.get('bio', '')
                follower_username = follower.get('username', '')
                
                # Process all followers with a username, even if bio is empty
                if follower_username:
                    # Analyze compatibility for all followers
                    compatibility = profile_matching_service.analyze_profile_compatibility(
                        username,
                        follower_username,
                        bio,  # Pass bio even if empty, service will handle it
                        user_id=current_user.id
                    )
                    results.append(compatibility)
                    processed_count += 1
            except Exception as e:
                logger.error(f"Error processing follower {follower.get('username', 'unknown')}: {str(e)}")
                continue
        
        # Get ranked profiles
        ranked_profiles = profile_matching_service.get_ranked_profiles(username)
        logger.info(f"Profile matching completed for user: {username}")
        
        # Return combined results
        return jsonify({
            'success': True,
            'message': 'Integrated analysis completed successfully',
            'analysis': analysis_result,
            'vector_store_name': store_name,
            'keywords_count': len(all_text),
            'ranked_profiles': ranked_profiles,
            'stats': {
                'total_followers': len(followers_data),
                'processed': processed_count
            }
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error in integrated analysis: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Route to get the current status of the integrated analysis
@integrated_workflow_bp.route('/integrated-analysis/status', methods=['GET'])
@cross_origin()
@login_required
def get_integrated_analysis_status():
    try:
        # Get the Twitter username from the Profile model
        profile = Profile.query.filter_by(user_id=current_user.id).first()
        if not profile or not profile.twitter_username:
            return jsonify({
                'success': False,
                'error': 'No profile with Twitter username found'
            }), 404
            
        username = profile.twitter_username
        
        # Get the analysis results if available
        vector_store = UserVectorStore.query.filter_by(username=username, user_id=current_user.id).first()
        document_analysis = DocumentAnalysis.query.filter_by(username=username).first()
        ranked_profiles = profile_matching_service.get_ranked_profiles(username)
        
        return jsonify({
            'success': True,
            'username': username,
            'has_vector_store': vector_store is not None,
            'vector_store_name': vector_store.vector_store_name if vector_store else None,
            'has_document_analysis': document_analysis is not None,
            'has_ranked_profiles': len(ranked_profiles) > 0,
            'ranked_profiles_count': len(ranked_profiles)
        })
        
    except Exception as e:
        logger.error(f"Error getting integrated analysis status: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Route to get the document analysis data
@integrated_workflow_bp.route('/document-analysis/<username>', methods=['GET'])
@cross_origin()
@login_required
def get_document_analysis(username):
    try:
        # Get the document analysis for the username and current user
        document_analysis = DocumentAnalysis.query.filter_by(username=username, user_id=current_user.id).first()
        if not document_analysis:
            return jsonify({
                'success': False,
                'error': f'No document analysis found for username: {username}'
            }), 404
        
        return jsonify({
            'success': True,
            'document_analysis': document_analysis.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error getting document analysis: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Route to get compatibility scores
@integrated_workflow_bp.route('/compatibility/<username>', methods=['GET'])
@cross_origin()
@login_required
def get_compatibility_scores(username):
    try:
        # Get the profile to verify username exists
        profile = Profile.query.first()
        if not profile or profile.twitter_username != username:
            return jsonify({
                'success': False,
                'error': 'Invalid username'
            }), 404

        # Get ranked profiles
        ranked_profiles = profile_matching_service.get_ranked_profiles(username)
        
        return jsonify({
            'success': True,
            'ranked_profiles': ranked_profiles
        })
        
    except Exception as e:
        logger.error(f"Error getting compatibility scores: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
