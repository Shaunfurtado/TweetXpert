# app/routes/content.py
from flask import Blueprint, request, jsonify
from datetime import datetime
from app.models.content import Content
from app.extensions import db
from flask_login import login_required, current_user
from flask_cors import cross_origin

content_bp = Blueprint('content', __name__)

@content_bp.route('/save', methods=['POST'])
@cross_origin()
@login_required
def save_content():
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
        
        # Create new content record
        new_content = Content(
            user_id=current_user.id,
            url=metadata.get('url', ''),
            timestamp=datetime.fromisoformat(metadata.get('timestamp').replace('Z', '+00:00')),
            extraction_type=metadata.get('type', 'unknown'),
            content=content_text
        )
        
        # Save to database
        db.session.add(new_content)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'content_id': new_content.id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500