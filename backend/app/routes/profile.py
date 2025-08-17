# app/routes/profile.py
from flask import Blueprint, jsonify, request
from app.models.content import Profile
from app.extensions import db
from flask_cors import cross_origin
from flask_login import login_required, current_user

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile', methods=['GET'])
@cross_origin()
@login_required
def get_profile():
    profile = Profile.query.filter_by(user_id=current_user.id).first()
    if not profile:
        profile = Profile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()
    return jsonify(profile.to_dict())

@profile_bp.route('/profile', methods=['PUT'])
@cross_origin()
@login_required
def update_profile():
    data = request.get_json()
    profile = Profile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        profile = Profile()
        db.session.add(profile)
    
    # Update fields
    if 'twitter_username' in data:
        profile.twitter_username = data['twitter_username']
    if 'bio' in data:
        profile.bio = data['bio']
    if 'keywords' in data:
        profile.set_keywords(data['keywords'])
    if 'tone' in data:
        profile.tone = data['tone']
    if 'tweet_length_preference' in data:
        profile.tweet_length_preference = data['tweet_length_preference']
    if 'target_audience' in data:
        profile.target_audience = data['target_audience']
    if 'hashtag_categories' in data:
        profile.set_hashtag_categories(data['hashtag_categories'])
    if 'engagement_goals' in data:
        profile.set_engagement_goals(data['engagement_goals'])
    if 'location' in data:
        profile.location = data['location']
    if 'avatar_code' in data:
        profile.avatar_code = data['avatar_code']
    
    db.session.commit()
    return jsonify(profile.to_dict())