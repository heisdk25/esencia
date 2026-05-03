"""
Flask application entry point for RAG-based document analysis system.
"""
import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
# Load environment variables
load_dotenv()

def create_app():
    """Application factory pattern."""
    app = Flask(__name__)
    
    # Enable CORS for all routes
    CORS(app)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'data', 'uploads')
    app.config['VECTOR_FOLDER'] = os.path.join(os.path.dirname(__file__), 'data', 'vectors')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # Ensure data directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['VECTOR_FOLDER'], exist_ok=True)
    
    # Verify Google API key is set
    if not os.getenv('GOOGLE_API_KEY'):
        print("WARNING: GOOGLE_API_KEY not set in environment variables")
    
    # Register blueprints
    from app.routes import documents, health
    app.register_blueprint(health.bp)
    app.register_blueprint(documents.bp)
    
    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
