import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import config

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()

def create_app(config_name=None):
    """Create and configure the Flask application with enterprise features"""
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    # Initialize database monitoring
    with app.app_context():
        from app.database_manager import init_database_monitoring
        init_database_monitoring(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # Create upload directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'profiles'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'items'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'lost_found'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'books'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'notes'), exist_ok=True)
    
    # Register blueprints
    from app.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.borrow_share import bp as borrow_bp
    app.register_blueprint(borrow_bp, url_prefix='/borrow')
    
    from app.lost_found import bp as lost_bp
    app.register_blueprint(lost_bp, url_prefix='/lost-found')
    
    from app.volunteer import bp as volunteer_bp
    app.register_blueprint(volunteer_bp, url_prefix='/volunteer')
    
    from app.books import bp as books_bp
    app.register_blueprint(books_bp, url_prefix='/books')
    
    from app.notes import bp as notes_bp
    app.register_blueprint(notes_bp, url_prefix='/notes')
    
    from app.api import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Import models to ensure they are known to SQLAlchemy
    from app import models
    
    return app