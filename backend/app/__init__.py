# app/__init__.py
from flask import Flask
from app.config import Config
from app.extensions import init_extensions
from app.routes.content import content_bp
from app.routes.generate import generate_bp
from app.routes.profile import profile_bp
from app.routes.content_history import content_history_bp
from app.routes.profile_analysis import profile_analysis_bp
# from app.routes.document_analysis import document_analysis_bp
from app.routes.vector_store import vector_store_bp
from app.routes.followers import followers_bp
from app.routes.integrated_workflow import integrated_workflow_bp
from app.routes.auth import auth_bp
from flask_cors import CORS

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    init_extensions(app)
    
    # Configure CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://127.0.0.1:5173"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
            "supports_credentials": True,
            "max_age": 3600
        }
    })
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(content_bp, url_prefix='/api')
    app.register_blueprint(generate_bp, url_prefix='/api')
    app.register_blueprint(profile_bp, url_prefix='/api')
    app.register_blueprint(content_history_bp, url_prefix='/api')
    app.register_blueprint(profile_analysis_bp, url_prefix='/api')
    app.register_blueprint(followers_bp, url_prefix='/api')
    # app.register_blueprint(document_analysis_bp, url_prefix='/api')
    app.register_blueprint(vector_store_bp, url_prefix='/api')
    app.register_blueprint(integrated_workflow_bp, url_prefix='/api')
    
    # Register error handlers
    @app.errorhandler(500)
    def handle_error(e):
        return {
            'success': False,
            'error': 'Internal server error'
        }, 500
    
    return app
