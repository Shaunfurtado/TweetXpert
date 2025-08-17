# app/models/content.py
from datetime import datetime
from app.extensions import db
from flask_login import current_user
import json

class Content(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    extraction_type = db.Column(db.String(50), nullable=False)
    content = db.Column(db.Text, nullable=False)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('contents', lazy=True))
    
    def __repr__(self):
        return f'<Content {self.id}: {self.extraction_type} from {self.url}>'

class Generation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    input_data = db.Column(db.Text, nullable=False)
    generated_tweet = db.Column(db.Text, nullable=False)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('generations', lazy=True))
    
    def __repr__(self):
        return f'<Generation {self.id}: {self.timestamp}>'

class Thread(db.Model):
    """Model to store Twitter thread information"""
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    generation_id = db.Column(db.Integer, db.ForeignKey('generation.id'), nullable=False)
    
    # Relationship with Generation
    generation = db.relationship('Generation', backref=db.backref('thread', uselist=False))
    
    # Relationship with ThreadTweet
    tweets = db.relationship('ThreadTweet', backref='thread', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Thread {self.id}: {self.timestamp}>'

class ThreadTweet(db.Model):
    """Model to store individual tweets in a thread"""
    id = db.Column(db.Integer, primary_key=True)
    thread_id = db.Column(db.Integer, db.ForeignKey('thread.id'), nullable=False)
    position = db.Column(db.Integer, nullable=False)  # Position in the thread (1, 2, 3, etc.)
    content = db.Column(db.Text, nullable=False)      # Tweet content
    transition = db.Column(db.Text, nullable=True)    # Transition text to the next tweet
    
    def __repr__(self):
        return f'<ThreadTweet {self.id}: Position {self.position}>'

class Profile(db.Model):
    __tablename__ = 'profile'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    twitter_username = db.Column(db.String(50))  # Added Twitter username field
    bio = db.Column(db.Text)
    keywords = db.Column(db.Text)  # Stored as JSON string
    tone = db.Column(db.String(50))
    tweet_length_preference = db.Column(db.String(20))
    target_audience = db.Column(db.String(100))
    hashtag_categories = db.Column(db.Text)  # Stored as JSON string
    engagement_goals = db.Column(db.Text)  # Stored as JSON string
    location = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    avatar_code = db.Column(db.Text)  # Add this new column
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('profile', uselist=False))
    
    def set_keywords(self, keywords):
        self.keywords = json.dumps(keywords)
    
    def get_keywords(self):
        return json.loads(self.keywords) if self.keywords else []
    
    def set_hashtag_categories(self, categories):
        self.hashtag_categories = json.dumps(categories)
    
    def get_hashtag_categories(self):
        return json.loads(self.hashtag_categories) if self.hashtag_categories else {}
    
    def set_engagement_goals(self, goals):
        self.engagement_goals = json.dumps(goals)
    
    def get_engagement_goals(self):
        return json.loads(self.engagement_goals) if self.engagement_goals else []
    
    def to_dict(self):
        return {
            'id': self.id,
            'twitter_username': self.twitter_username,
            'bio': self.bio,
            'keywords': self.get_keywords(),
            'tone': self.tone,
            'tweet_length_preference': self.tweet_length_preference,
            'target_audience': self.target_audience,
            'hashtag_categories': self.get_hashtag_categories(),
            'engagement_goals': self.get_engagement_goals(),
            'location': self.location,
            'avatar_code': self.avatar_code,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Profile {self.id}>'

class ProfileAnalysis(db.Model):
    """Model to store analyzed Twitter profile data"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(255), nullable=False, name='profile_analysis_name')  # Store the profile name
    profile_data = db.Column(db.Text, nullable=False)  # Stored as JSON string
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('profile_analyses', lazy=True))
    
    def set_profile_data(self, data):
        """Store profile analysis data as JSON string"""
        self.profile_data = json.dumps(data)
    
    def get_profile_data(self):
        """Retrieve profile analysis data as Python dictionary"""
        return json.loads(self.profile_data) if self.profile_data else {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'profile_data': self.get_profile_data(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<ProfileAnalysis {self.id}: {self.name}>'