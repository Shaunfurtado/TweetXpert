# app/routes/profile_analysis.py
from flask import Blueprint, jsonify, request
from app.models.content import ProfileAnalysis
from app.extensions import db
from flask_cors import cross_origin
from flask_login import login_required, current_user
import json

profile_analysis_bp = Blueprint('profile_analysis', __name__)

@profile_analysis_bp.route('/profile-analyses', methods=['GET', 'POST'])
@cross_origin()
@login_required
def get_profile_analyses():
    if not current_user or not current_user.is_authenticated:
        return jsonify({
            'success': False,
            'error': 'Authentication required'
        }), 401

    if request.method == 'POST':
        try:
            data = request.get_json()
            if not data or 'name' not in data or 'profile_data' not in data:
                return jsonify({
                    'success': False,
                    'error': 'Missing required fields'
                }), 400

            # Ensure user is authenticated and has an ID
            if not current_user or not current_user.is_authenticated or not current_user.id:
                return jsonify({
                    'success': False,
                    'error': 'User not authenticated'
                }), 401

            # Create the analysis object with all required fields
            analysis = ProfileAnalysis(
                user_id=current_user.id,
                name=data['name'],
                profile_data=json.dumps(data['profile_data'])
            )
            
            # Verify user_id is set
            if not analysis.user_id:
                return jsonify({
                    'success': False,
                    'error': 'User ID not set'
                }), 400
            
            # Verify user_id is set
            if not analysis.user_id:
                return jsonify({
                    'success': False,
                    'error': 'User ID not set'
                }), 400
            
            db.session.add(analysis)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'analysis': analysis.to_dict()
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    try:
        # Get all profile analyses for the current user
        analyses = ProfileAnalysis.query.filter_by(user_id=current_user.id).all()
        
        # Ensure we only return analyses for the current user
        analyses_data = []
        for analysis in analyses:
            if analysis.user_id == current_user.id:
                analysis_dict = analysis.to_dict()
                analysis_dict['user_id'] = analysis.user_id  # Include user_id in response
                analyses_data.append(analysis_dict)
        
        return jsonify({
            'success': True,
            'analyses': analyses_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@profile_analysis_bp.route('/profile-analysis/<int:analysis_id>', methods=['DELETE'])
@cross_origin()
@login_required
def delete_profile_analysis(analysis_id):
    try:
        # Ensure user can only delete their own profile analyses
        analysis = ProfileAnalysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
        if not analysis or analysis.user_id != current_user.id:
            return jsonify({
                'success': False,
                'error': 'Profile analysis not found or unauthorized'
            }), 404
            
        db.session.delete(analysis)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profile analysis deleted successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@profile_analysis_bp.route('/profile-analysis/<int:analysis_id>', methods=['GET'])
@cross_origin()
@login_required
def get_profile_analysis(analysis_id):
    try:
        analysis = ProfileAnalysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
        if not analysis:
            return jsonify({
                'success': False,
                'error': 'Profile analysis not found or unauthorized'
            }), 404
            
        return jsonify({
            'success': True,
            'analysis': analysis.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
