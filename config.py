import os
from datetime import timedelta
from dotenv import load_dotenv
import logging

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database Configuration - For development, use SQLite if MySQL not available
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///campusconnect.db'
    
    # Database Performance & Reliability Settings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_RECORD_QUERIES = True
    SQLALCHEMY_ECHO = False  # Set to True for SQL debugging
    
    # Connection Pool Settings (Critical for Production)
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,          # Number of connections to maintain
        'pool_timeout': 20,        # Timeout for getting connection from pool
        'pool_recycle': 3600,      # Recycle connections every hour
        'pool_pre_ping': True,     # Validate connections before use
        'max_overflow': 20,        # Additional connections beyond pool_size
        'echo': False,             # SQL query logging
        'connect_args': {
            'connect_timeout': 10,  # Connection timeout
            'read_timeout': 30,     # Read timeout
            'write_timeout': 30,    # Write timeout
            'charset': 'utf8mb4',   # Proper UTF-8 support
            'autocommit': False     # Manual transaction control
        }
    }
    
    # Database Monitoring & Logging
    SQLALCHEMY_RECORD_QUERIES = True
    DATABASE_QUERY_TIMEOUT = 30
    SLOW_DB_QUERY_TIME = 0.5  # Log queries slower than 500ms
    
    # Security Settings
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
    
    # Upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Session settings - Security: Limit session lifetime
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)  # 24 hours max
    
    # Pagination
    POSTS_PER_PAGE = 12

class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False
    
class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    # Override engine options for SQLite
    SQLALCHEMY_ENGINE_OPTIONS = {}

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}