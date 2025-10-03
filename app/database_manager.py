"""
Enterprise-Grade Database Manager
Professional database connection handling with monitoring and recovery
"""

import logging
import time
from functools import wraps
from sqlalchemy import text, event
from sqlalchemy.exc import (
    OperationalError, 
    DisconnectionError, 
    IntegrityError,
    DatabaseError
)
from flask import current_app, g
from app import db


class DatabaseManager:
    """Enterprise database connection manager with monitoring and recovery"""
    
    def __init__(self):
        self.connection_attempts = 0
        self.max_retries = 3
        self.retry_delay = 1
        self.logger = logging.getLogger(__name__)
        
    def test_connection(self):
        """Test database connectivity with detailed diagnostics"""
        try:
            start_time = time.time()
            
            # Test basic connectivity
            result = db.session.execute(text('SELECT 1 as test_connection'))
            connection_time = (time.time() - start_time) * 1000
            
            # Test database existence and permissions
            db_info = db.session.execute(text('''
                SELECT 
                    DATABASE() as current_db,
                    USER() as current_user,
                    VERSION() as mysql_version,
                    NOW() as server_time
            ''')).fetchone()
            
            # Test table access
            tables_result = db.session.execute(text('''
                SELECT COUNT(*) as table_count 
                FROM information_schema.tables 
                WHERE table_schema = DATABASE()
            ''')).fetchone()
            
            return {
                'status': 'connected',
                'connection_time_ms': round(connection_time, 2),
                'database': db_info.current_db,
                'user': db_info.current_user,
                'mysql_version': db_info.mysql_version,
                'server_time': db_info.server_time,
                'table_count': tables_result.table_count,
                'pool_status': self.get_pool_status()
            }
            
        except Exception as e:
            self.logger.error(f"Database connection test failed: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_pool_status(self):
        """Get connection pool statistics"""
        try:
            pool = db.engine.pool
            return {
                'pool_size': pool.size(),
                'checked_in': pool.checkedin(),
                'checked_out': pool.checkedout(),
                'overflow': pool.overflow(),
                'invalid': pool.invalid()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def retry_on_database_error(self, max_retries=3):
        """Decorator for automatic retry on database connection errors"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_retries + 1):
                    try:
                        return func(*args, **kwargs)
                    except (OperationalError, DisconnectionError) as e:
                        last_exception = e
                        if attempt < max_retries:
                            self.logger.warning(
                                f"Database operation failed (attempt {attempt + 1}/{max_retries + 1}): {str(e)}"
                            )
                            time.sleep(self.retry_delay * (attempt + 1))
                            db.session.rollback()
                        else:
                            self.logger.error(f"Database operation failed after {max_retries + 1} attempts")
                            break
                    except IntegrityError as e:
                        # Don't retry integrity errors (data validation issues)
                        self.logger.error(f"Data integrity error: {str(e)}")
                        db.session.rollback()
                        raise e
                    except Exception as e:
                        self.logger.error(f"Unexpected database error: {str(e)}")
                        db.session.rollback()
                        raise e
                
                raise last_exception
            return wrapper
        return decorator
    
    def safe_execute(self, operation_func, *args, **kwargs):
        """Safely execute database operations with automatic retry"""
        @self.retry_on_database_error()
        def execute():
            return operation_func(*args, **kwargs)
        
        return execute()
    
    def log_slow_queries(self, statement, parameters, context, executemany):
        """Log slow database queries for performance monitoring"""
        start_time = time.time()
        
        def log_if_slow():
            duration = time.time() - start_time
            if duration > current_app.config.get('SLOW_DB_QUERY_TIME', 0.5):
                self.logger.warning(
                    f"Slow query detected ({duration:.3f}s): {statement}"
                )
        
        return log_if_slow


# Global database manager instance
db_manager = DatabaseManager()


def init_database_monitoring(app):
    """Initialize database monitoring and logging"""
    
    # Set up query logging
    @event.listens_for(db.engine, "before_cursor_execute")
    def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        context._query_start_time = time.time()
    
    @event.listens_for(db.engine, "after_cursor_execute") 
    def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        total = time.time() - context._query_start_time
        
        # Log slow queries
        if total > app.config.get('SLOW_DB_QUERY_TIME', 0.5):
            app.logger.warning(f"Slow query ({total:.3f}s): {statement[:100]}...")
        
        # Store query stats
        if not hasattr(g, 'query_times'):
            g.query_times = []
        g.query_times.append(total)


def create_user_safely(user_data):
    """Create user with enterprise-grade error handling"""
    from app.models import User
    
    @db_manager.retry_on_database_error()
    def _create_user():
        try:
            # Check for existing user
            existing_user = User.query.filter(
                db.or_(
                    User.username == user_data['username'].lower(),
                    User.email == user_data['email'].lower(),
                    User.student_id == user_data['student_id'].upper()
                )
            ).first()
            
            if existing_user:
                return {
                    'success': False,
                    'error': 'User already exists',
                    'field': 'username' if existing_user.username == user_data['username'].lower() 
                           else 'email' if existing_user.email == user_data['email'].lower()
                           else 'student_id'
                }
            
            # Create new user
            user = User(
                username=user_data['username'].lower(),
                email=user_data['email'].lower(),
                first_name=user_data['first_name'].title(),
                last_name=user_data['last_name'].title(),
                phone=user_data.get('phone', ''),
                student_id=user_data['student_id'].upper(),
                course=user_data['course'],
                year_of_study=user_data['year_of_study'],
                department=user_data['department'],
                is_hosteller=user_data.get('is_hosteller', False),
                hostel_name=user_data.get('hostel_name', ''),
                room_number=user_data.get('room_number', ''),
                is_verified=False,
                is_active=True
            )
            
            user.set_password(user_data['password'])
            
            db.session.add(user)
            db.session.commit()
            
            return {
                'success': True,
                'user_id': user.id,
                'message': 'User created successfully'
            }
            
        except IntegrityError as e:
            db.session.rollback()
            return {
                'success': False,
                'error': 'Data validation error',
                'details': str(e)
            }
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': 'Database error occurred',
                'details': str(e)
            }
    
    return _create_user()


def authenticate_user_safely(username, password):
    """Authenticate user with enterprise-grade error handling"""
    from app.models import User
    
    @db_manager.retry_on_database_error()
    def _authenticate():
        try:
            # Find user by username or email
            user = User.query.filter(
                db.or_(
                    User.username == username.lower(),
                    User.email == username.lower()
                )
            ).first()
            
            if user and user.check_password(password):
                if not user.is_active:
                    return {
                        'success': False,
                        'error': 'Account is deactivated',
                        'user': None
                    }
                
                return {
                    'success': True,
                    'user': user,
                    'message': 'Authentication successful'
                }
            else:
                return {
                    'success': False,
                    'error': 'Invalid username or password',
                    'user': None
                }
                
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': 'Authentication error occurred',
                'details': str(e),
                'user': None
            }
    
    return _authenticate()