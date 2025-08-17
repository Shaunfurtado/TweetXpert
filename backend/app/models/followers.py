# app/models/followers.py
from datetime import datetime
from app.extensions import db
from flask_login import current_user
import json

class Follower(db.Model):
    __tablename__ = 'followers'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False, index=True)  # The profile username these followers belong to
    url = db.Column(db.String(500), nullable=False)  # The URL where followers were extracted from
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    content = db.Column(db.Text, nullable=False)  # The JSON string containing follower data
    count = db.Column(db.Integer, nullable=False)  # Number of followers extracted
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('followers', lazy=True))
    
    def __repr__(self):
        return f'<Follower {self.id}: {self.username} from {self.url}>'
    
    def get_followers_data(self):
        """Convert stored JSON string to Python object"""
        try:
            return json.loads(self.content)
        except:
            return []
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'url': self.url,
            'timestamp': self.timestamp.isoformat(),
            'followers_count': len(self.get_followers_data())
        }

class UserVectorStore(db.Model):
    __tablename__ = 'user_vector_stores'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    vector_store_name = db.Column(db.String(200), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('vector_stores', lazy=True))
    
    def __repr__(self):
        return f'<UserVectorStore {self.username}: {self.vector_store_name}>'
    
    def to_dict(self):
        return {
            'username': self.username,
            'vector_store_name': self.vector_store_name,
            'created_at': self.created_at.isoformat()
        }

class ProfileEmbedding(db.Model):
    __tablename__ = 'profile_embeddings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False, index=True)  # The username of the profile
    bio = db.Column(db.Text)  # The profile bio text
    embedding = db.Column(db.Text, nullable=False)  # The JSON string containing the embedding vector
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('profile_embeddings', lazy=True))
    
    def __repr__(self):
        return f'<ProfileEmbedding {self.id}: {self.username}>'
    
    def get_embedding(self):
        """Convert stored JSON string to Python object"""
        try:
            return json.loads(self.embedding)
        except:
            return []
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'bio': self.bio,
            'created_at': self.created_at.isoformat()
        }

class ProfileCompatibility(db.Model):
    __tablename__ = 'profile_compatibility'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False, index=True)  # The username whose vector store was used
    profile_username = db.Column(db.String(100), nullable=False, index=True)  # The username of the matched profile
    compatibility_score = db.Column(db.Float, nullable=False)  # The calculated compatibility score
    bio_similarity = db.Column(db.Float)  # The bio similarity score component
    following_similarity = db.Column(db.Float)  # The following similarity score component
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('profile_compatibilities', lazy=True))
    
    def __repr__(self):
        return f'<ProfileCompatibility {self.id}: {self.username} -> {self.profile_username}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'profile_username': self.profile_username,
            'compatibility_score': self.compatibility_score,
            'bio_similarity': self.bio_similarity,
            'following_similarity': self.following_similarity,
            'created_at': self.created_at.isoformat()
        }

class DocumentAnalysis(db.Model):
    __tablename__ = 'document_analyses'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False, index=True)  # The username this analysis belongs to
    document_text = db.Column(db.Text, nullable=False)  # The original document text
    analysis_result = db.Column(db.Text, nullable=False)  # The JSON string containing analysis results
    keywords_count = db.Column(db.Integer)  # Number of keywords extracted
    vector_store_name = db.Column(db.String(200))  # Name of the associated vector store
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationship with User
    user = db.relationship('User', backref=db.backref('document_analyses', lazy=True))
    
    def __repr__(self):
        return f'<DocumentAnalysis {self.id}: {self.username} at {self.timestamp}>'
    
    def get_analysis_result(self):
        """Convert stored JSON string to Python object"""
        try:
            return json.loads(self.analysis_result)
        except:
            return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'document_text': self.document_text,
            'analysis_result': self.get_analysis_result(),
            'keywords_count': self.keywords_count,
            'vector_store_name': self.vector_store_name,
            'timestamp': self.timestamp.isoformat()
        }