"""
Main Application File for Malaria Prediction System
Initializes Flask app, database, authentication, and ML model
"""

import os
from flask import Flask
from flask_login import LoginManager
from models import db, User
from routes import main
from ml_model import MalariaPredictor
from config import Config


def create_app(config_class=Config):
    """
    Application factory pattern
    Creates and configures the Flask application
    """
    # Initialize Flask app
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize database
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'main.login'
    login_manager.login_message = 'Please login to access this page'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login"""
        return User.query.get(int(user_id))
    
    # Register blueprints
    app.register_blueprint(main)
    
    # Load ML model (only once at startup)
    print("\n" + "="*60)
    print("Loading Machine Learning Model...")
    print("="*60)
    app.predictor = MalariaPredictor(
        model_path=app.config['MODEL_PATH'],
        scaler_path=app.config['SCALER_PATH']
    )
    print("="*60 + "\n")
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("Database tables created/verified")
    
    return app


if __name__ == '__main__':
    """
    Run the application
    """
    # Create the app
    app = create_app()
    
    # Determine host/port from environment with sensible defaults
    port = int(os.environ.get('PORT', 5001))
    host = os.environ.get('HOST', '0.0.0.0')

    # Print startup information
    print("\n" + "="*60)
    print("MALARIA SEVERITY PREDICTION SYSTEM")
    print("="*60)
    print("Server starting...")
    display_host = '127.0.0.1' if host in ('0.0.0.0', '::') else host
    print(f"Access the application at: http://{display_host}:{port}")
    print("Press CTRL+C to stop the server")
    print("="*60 + "\n")

    # Run the Flask development server
    app.run(debug=True, host=host, port=port)
