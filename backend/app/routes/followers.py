# app/routes/followers.py
from flask import Blueprint, request, jsonify
from datetime import datetime
from app.models.followers import Follower
from app.extensions import db
from flask_cors import cross_origin
from flask_login import login_required, current_user
import json

followers_bp = Blueprint('followers', __name__)

@followers_bp.route('/save-followers', methods=['POST'])
@cross_origin()
@login_required
def save_followers():
    try:
        data = request.get_json()
        
        # Validate request
        if not data or 'content' not in data or 'metadata' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing content or metadata'
            }), 400
        
        content_text = data['content']
        metadata = data['metadata']
        
        # Validate username
        if 'username' not in metadata or not metadata['username']:
            return jsonify({
                'success': False,
                'error': 'Missing username in metadata'
            }), 400
            
        # Validate content format
        try:
            followers_data = json.loads(content_text)
            if not isinstance(followers_data, list):
                return jsonify({
                    'success': False,
                    'error': 'Content must be a JSON array'
                }), 400
        except json.JSONDecodeError:
            return jsonify({
                'success': False,
                'error': 'Invalid JSON content format'
            }), 400
        
        username = metadata.get('username', '')
        url = metadata.get('url', '')
        timestamp = datetime.fromisoformat(metadata.get('timestamp').replace('Z', '+00:00'))
        count = metadata.get('count', 0)
        
        # Check if we already have a record for this username and user
        existing_follower = Follower.query.filter_by(username=username, user_id=current_user.id).first()
        
        if existing_follower:
            # Update existing record instead of creating a new one
            existing_follower.url = url
            existing_follower.timestamp = timestamp
            existing_follower.content = content_text
            existing_follower.count = count
            new_followers = existing_follower
        else:
            # Create new followers record if none exists
            new_followers = Follower(
                user_id=current_user.id,
                username=username,
                url=url,
                timestamp=timestamp,
                content=content_text,
                count=count
            )
            db.session.add(new_followers)
        
        # Save to database
        db.session.commit()
        
        return jsonify({
            'success': True,
            'followers_id': new_followers.id,
            'followers_count': len(new_followers.get_followers_data())
        })
        
    except Exception as e:
        db.session.rollback()
        print(f'Error saving followers: {str(e)}')
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@followers_bp.route('/followers/<username>', methods=['GET'])
@cross_origin()
@login_required
def get_followers(username):
    try:
        # Get followers for a specific username and user
        followers = Follower.query.filter_by(username=username, user_id=current_user.id).order_by(Follower.timestamp.desc()).first()
        
        if not followers:
            return jsonify({
                'success': False,
                'error': f'No followers found for username: {username}'
            }), 404
            
        return jsonify({
            'success': True,
            'data': {
                'profile': username,
                'followers': followers.get_followers_data(),
                'count': len(followers.get_followers_data()),
                'timestamp': followers.timestamp.isoformat()
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
