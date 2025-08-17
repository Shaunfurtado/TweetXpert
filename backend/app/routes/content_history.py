# backend\app\routes\content_history.py
from flask import Blueprint, jsonify
from app.services.content_history import get_all_generated_content
from app.models.content import Generation, Thread
from app.extensions import db
from flask_cors import cross_origin
from flask_login import login_required

content_history_bp = Blueprint('content_history', __name__)

@content_history_bp.route('/content-history', methods=['GET'])
@cross_origin()
@login_required
def get_content_history():
    try:
        content = get_all_generated_content()
        return jsonify({
            'success': True,
            'data': content
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@content_history_bp.route('/tweet/<int:tweet_id>', methods=['DELETE'])
@cross_origin()
@login_required
def delete_tweet(tweet_id):
    try:
        tweet = Generation.query.get(tweet_id)
        if not tweet:
            return jsonify({
                'success': False,
                'error': 'Tweet not found'
            }), 404
            
        db.session.delete(tweet)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Tweet deleted successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@content_history_bp.route('/thread/<int:thread_id>', methods=['DELETE'])
@cross_origin()
@login_required
def delete_thread(thread_id):
    try:
        thread = Thread.query.get(thread_id)
        if not thread:
            return jsonify({
                'success': False,
                'error': 'Thread not found'
            }), 404
            
        db.session.delete(thread)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Thread deleted successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500