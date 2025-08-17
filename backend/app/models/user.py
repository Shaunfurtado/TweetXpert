# app/models/user.py
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # One-to-one relationship with UserData
    user_data = db.relationship('UserData', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'credits': self.user_data.credits if self.user_data else 0
        }
    
    def __repr__(self):
        return f'<User {self.username}>'

class UserData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    credits = db.Column(db.Integer, default=1000, nullable=False)  # Default 100 credits
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def deduct_credits(self, amount):
        """
        Deduct credits from user's balance
        Returns True if successful, False if insufficient credits
        """
        if self.credits < amount:
            return False
        self.credits -= amount
        return True
    
    def add_credits(self, amount):
        """Add credits to user's balance"""
        self.credits += amount
        return True
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'credits': self.credits,
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<UserData {self.user_id}>'
