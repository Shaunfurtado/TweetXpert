# backend\app\routes\generate.py
from flask import Blueprint, jsonify, request
from sqlalchemy import desc
from app.models.content import Content, Generation, Thread, ThreadTweet, Profile, ProfileAnalysis
from app.services.llm_service import LLMService
from app.extensions import db
from flask_cors import cross_origin
from flask_login import login_required, current_user
import json
from app.models.user import UserData

generate_bp = Blueprint('generate', __name__)
llm_service = LLMService()

@generate_bp.route('/generate', methods=['POST'])
@cross_origin()
@login_required
def generate_tweet():
    # Check if user has enough credits (10 credits per tweet generation)
    REQUIRED_CREDITS = 10
    
    if not current_user.user_data or not current_user.user_data.deduct_credits(REQUIRED_CREDITS):
        return jsonify({
            'success': False,
            'error': 'Insufficient credits. This action requires 10 credits.'
        }), 403
    try:
        # Get request data
        data = request.get_json()
        selected_profile_id = data.get('selected_profile_id') if data else None

        # Get the most recent 'current' type content for the current user
        current_content = Content.query.filter_by(
            user_id=current_user.id,
            extraction_type='current'
        ).order_by(desc(Content.timestamp)).first()
            
        if not current_content:
            return jsonify({
                'success': False,
                'error': 'No current content available.'
            }), 404
        
        # Try to get the matching 'full' type content for the same URL and user
        full_content = Content.query.filter_by(
            user_id=current_user.id,
            extraction_type='full',
            url=current_content.url
        ).order_by(desc(Content.timestamp)).first()
        
        # Get user profile
        profile = Profile.query.filter_by(user_id=current_user.id).first()
        if not profile:
            profile = Profile(user_id=current_user.id)
            db.session.add(profile)
            db.session.commit()
        
        # Get selected profile analysis if profile_id is provided
        selected_profile = None
        if selected_profile_id:
            selected_profile = ProfileAnalysis.query.filter_by(
                id=selected_profile_id,
                user_id=current_user.id
            ).first()
        
        # Prepare profile information
        profile_info = f"Personal Profile Information:\nTone: {profile.tone or 'Not specified'}\nTarget Audience: {profile.target_audience or 'Not specified'}\nTweet Length Preference: {profile.tweet_length_preference or 'Not specified'}\nKeywords: {', '.join(profile.get_keywords()) if profile.get_keywords() else 'Not specified'}\n\n"
        
        # Add selected profile information if available
        if selected_profile:
            profile_info += f"Selected Profile Information:\nProfile: {selected_profile.name}\n{json.dumps(selected_profile.get_profile_data(), indent=2)}\n\n"
        
        # Prepare combined content based on availability
        if full_content:
            combined_content = f"{profile_info}URL: {current_content.url}\n\nCurrent content:\n{current_content.content}\n\nFull content:\n{full_content.content}"
        else:
            combined_content = f"{profile_info}URL: {current_content.url}\n\nCurrent content:\n{current_content.content}"
        
        # Generate tweet using LLM service
        generated_tweet = llm_service.generate_tweet(combined_content)
        
        # Store the generation in the database
        new_generation = Generation(
            user_id=current_user.id,
            input_data=combined_content,
            generated_tweet=generated_tweet
        )
        
        db.session.add(new_generation)
        db.session.commit()
        
        # Return the generated tweet
        return jsonify({
            'success': True,
            'tweet': generated_tweet,
            'generation_id': new_generation.id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@generate_bp.route('/generate_thread', methods=['POST'])
@cross_origin()
@login_required
def generate_thread():
    # Check if user has enough credits (25 credits per thread generation)
    REQUIRED_CREDITS = 25
    
    if not current_user.user_data or not current_user.user_data.deduct_credits(REQUIRED_CREDITS):
        return jsonify({
            'success': False,
            'error': 'Insufficient credits. This action requires 25 credits.'
        }), 403
    try:
        # Get request data
        data = request.get_json()
        selected_profile_id = data.get('selected_profile_id') if data else None

        # Get the most recent 'current' type content for the current user
        current_content = Content.query.filter_by(
            user_id=current_user.id,
            extraction_type='current'
        ).order_by(desc(Content.timestamp)).first()
            
        if not current_content:
            return jsonify({
                'success': False,
                'error': 'No current content available.'
            }), 404
        
        # Try to get the matching 'full' type content for the same URL and user
        full_content = Content.query.filter_by(
            user_id=current_user.id,
            extraction_type='full',
            url=current_content.url
        ).order_by(desc(Content.timestamp)).first()
        
        # Get user profile
        profile = Profile.query.filter_by(user_id=current_user.id).first()
        if not profile:
            profile = Profile(user_id=current_user.id)
            db.session.add(profile)
            db.session.commit()
        
        # Get selected profile analysis if profile_id is provided
        selected_profile = None
        if selected_profile_id:
            selected_profile = ProfileAnalysis.query.filter_by(
                id=selected_profile_id,
                user_id=current_user.id
            ).first()
        
        # Prepare profile information
        profile_info = f"Personal Profile Information:\nTone: {profile.tone or 'Not specified'}\nTarget Audience: {profile.target_audience or 'Not specified'}\nTweet Length Preference: {profile.tweet_length_preference or 'Not specified'}\nKeywords: {', '.join(profile.get_keywords()) if profile.get_keywords() else 'Not specified'}\n\n"
        
        # Add selected profile information if available
        if selected_profile:
            profile_info += f"Selected Profile Information:\nProfile: {selected_profile.name}\n{json.dumps(selected_profile.get_profile_data(), indent=2)}\n\n"
        
        # Prepare combined content based on availability
        if full_content:
            combined_content = f"{profile_info}URL: {current_content.url}\n\nCurrent content:\n{current_content.content}\n\nFull content:\n{full_content.content}"
        else:
            combined_content = f"{profile_info}URL: {current_content.url}\n\nCurrent content:\n{current_content.content}"
        
        # Generate thread using LLM service
        thread_data = llm_service.generate_thread(combined_content)
        
        # Extract first tweet for the Generation record
        first_tweet = thread_data.get("thread", [])[0].get("tweet", "") if thread_data.get("thread") else ""
        
        # Store the generation in the database
        new_generation = Generation(
            user_id=current_user.id,
            input_data=combined_content,
            generated_tweet=first_tweet
        )
        
        db.session.add(new_generation)
        db.session.flush()  # Flush to get the generation ID
        
        # Create the Thread record
        new_thread = Thread(generation_id=new_generation.id)
        db.session.add(new_thread)
        db.session.flush()  # Flush to get the thread ID
        
        # Create ThreadTweet records for each tweet in the thread
        for tweet_data in thread_data.get("thread", []):
            new_tweet = ThreadTweet(
                thread_id=new_thread.id,
                position=tweet_data.get("id", 0),
                content=tweet_data.get("tweet", ""),
                transition=tweet_data.get("transition", "")
            )
            db.session.add(new_tweet)
        
        db.session.commit()
        
        # Prepare the response with thread data
        response_thread = {
            "thread": [
                {
                    "id": tweet.position,
                    "tweet": tweet.content,
                    "transition": tweet.transition
                } for tweet in new_thread.tweets
            ]
        }
        
        # Return the generated thread
        return jsonify({
            'success': True,
            'thread': response_thread,
            'generation_id': new_generation.id,
            'thread_id': new_thread.id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@generate_bp.route('/analyze-profile', methods=['POST'])
@cross_origin()
@login_required
def analyze_profile():
    # Check if user has enough credits (15 credits per profile analysis)
    REQUIRED_CREDITS = 15
    
    if not current_user.user_data or not current_user.user_data.deduct_credits(REQUIRED_CREDITS):
        return jsonify({
            'success': False,
            'error': 'Insufficient credits. This action requires 15 credits.'
        }), 403
    try:
        # Get profile data from request body
        data = request.get_json()
        if not data or 'profile_data' not in data:
            return jsonify({
                'success': False,
                'error': 'No profile data provided in request.'
            }), 400

        profile_data = data['profile_data']
        
        # Get user profile
        profile = Profile.query.filter_by(user_id=current_user.id).first()
        if not profile:
            profile = Profile(user_id=current_user.id)
            db.session.add(profile)
            db.session.commit()
        
        # Send profile data to LLM for analysis
        analyzed_profile = llm_service.analyze_profile(json.dumps(profile_data))

        # Store analysis in ProfileAnalysis table
        new_profile_analysis = ProfileAnalysis(
            user_id=current_user.id,  # Set the user_id from current_user
            name=profile_data.get('name', 'Unknown'),  # Get name from profile data
            profile_data=json.dumps(analyzed_profile)
        )

        db.session.add(new_profile_analysis)
        db.session.commit()

        return jsonify({
            'success': True,
            'profile_analysis': analyzed_profile,
            'analysis_id': new_profile_analysis.id
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
