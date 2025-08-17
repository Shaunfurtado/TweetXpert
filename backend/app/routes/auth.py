# app/routes/auth.py
from flask import Blueprint, request, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app.models.user import User, UserData
from app.extensions import db
from flask_cors import cross_origin
import json

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@cross_origin()
def register():
    try:
        data = request.get_json()
        
        # Validate required fields
        if not all(key in data for key in ['username', 'email', 'password']):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        # Check if username or email already exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({
                'success': False,
                'error': 'Username already exists'
            }), 400
            
        if User.query.filter_by(email=data['email']).first():
            return jsonify({
                'success': False,
                'error': 'Email already exists'
            }), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email']
        )
        user.set_password(data['password'])
        
        # Add user to database
        db.session.add(user)
        db.session.flush()  # Get user ID without committing
        
        # Create user data with initial credits
        user_data = UserData(user_id=user.id)
        db.session.add(user_data)
        
        db.session.commit()
        
        # Log in the user
        login_user(user)
        
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@auth_bp.route('/login', methods=['POST'])
@cross_origin()
def login():
    try:
        data = request.get_json()
        
        # Validate required fields
        if not all(key in data for key in ['username', 'password']):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        # Find user by username
        user = User.query.filter_by(username=data['username']).first()
        
        # Check if user exists and password is correct
        if not user or not user.check_password(data['password']):
            return jsonify({
                'success': False,
                'error': 'Invalid username or password'
            }), 401
        
        # Log in the user
        login_user(user)
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': user.to_dict()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@auth_bp.route('/logout', methods=['POST'])
@cross_origin()
@login_required
def logout():
    try:
        logout_user()
        return jsonify({
            'success': True,
            'message': 'Logout successful'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@auth_bp.route('/user', methods=['GET'])
@cross_origin()
@login_required
def get_user():
    try:
        return jsonify({
            'success': True,
            'user': current_user.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@auth_bp.route('/credits', methods=['GET'])
@cross_origin()
@login_required
def get_credits():
    try:
        # Ensure user has UserData record
        if not current_user.user_data:
            user_data = UserData(user_id=current_user.id)
            db.session.add(user_data)
            db.session.commit()
            
        return jsonify({
            'success': True,
            'credits': current_user.user_data.credits
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
