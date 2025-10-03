from flask import render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from app.main import bp
from app.models import User, Item, LostFoundItem, Book, Note, Volunteer
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func, desc

@bp.route('/')
@bp.route('/index')
def index():
    """Landing page with amazing features showcase"""
    # Get some statistics for the landing page
    stats = {
        'total_users': User.query.count(),
        'total_items': Item.query.count(),
        'total_books': Book.query.filter_by(is_available=True).count(),
        'total_notes': Note.query.filter_by(is_public=True).count(),
        'active_volunteers': Volunteer.query.filter_by(status='active').count()
    }
    
    # Get featured content
    featured_items = Item.query.filter_by(is_available=True).limit(6).all()
    recent_notes = Note.query.filter_by(is_public=True).order_by(desc(Note.date_uploaded)).limit(4).all()
    
    return render_template('main/index.html', 
                         title='Welcome to CampusConnect',
                         stats=stats,
                         featured_items=featured_items,
                         recent_notes=recent_notes)

@bp.route('/dashboard')
@login_required
def dashboard():
    """Personalized dashboard for logged-in users"""
    # Get user's activity summary
    user_stats = {
        'my_items': current_user.items.count(),
        'borrowed_items': current_user.borrowed_items.filter_by(status='active').count(),
        'my_notes': current_user.notes.count(),
        'my_books': current_user.books.filter_by(is_available=True).count()
    }
    
    # Recent activities
    recent_borrow_requests = current_user.lent_items.order_by(desc('date_created')).limit(5).all()
    recent_items = current_user.items.order_by(desc(Item.date_posted)).limit(4).all()
    
    # Recommendations based on user's course and interests
    recommended_notes = Note.query.filter_by(
        course=current_user.course, 
        is_public=True
    ).filter(Note.author_id != current_user.id).limit(4).all()
    
    recommended_books = Book.query.filter_by(
        course=current_user.course,
        is_available=True
    ).filter(Book.seller_id != current_user.id).limit(4).all()
    
    # Notifications count
    notifications_count = 0  # This would be implemented with real notifications
    
    return render_template('main/dashboard.html',
                         title='Dashboard',
                         user_stats=user_stats,
                         recent_borrow_requests=recent_borrow_requests,
                         recent_items=recent_items,
                         recommended_notes=recommended_notes,
                         recommended_books=recommended_books,
                         notifications_count=notifications_count)

@bp.route('/explore')
def explore():
    """Explore page showing all categories"""
    categories = {
        'borrow_share': {
            'title': 'Borrow & Share',
            'description': 'Share items with fellow students',
            'icon': 'fas fa-exchange-alt',
            'color': 'primary',
            'url': 'borrow_share.index'
        },
        'lost_found': {
            'title': 'Lost & Found',
            'description': 'Report lost items or help others find theirs',
            'icon': 'fas fa-search',
            'color': 'warning',
            'url': 'lost_found.index'
        },
        'volunteer': {
            'title': 'Volunteer',
            'description': 'Join volunteer activities and make a difference',
            'icon': 'fas fa-hands-helping',
            'color': 'success',
            'url': 'volunteer.index'
        },
        'books': {
            'title': 'Book Marketplace',
            'description': 'Buy and sell academic books',
            'icon': 'fas fa-book',
            'color': 'info',
            'url': 'books.index'
        },
        'notes': {
            'title': 'Notes Sharing',
            'description': 'Share and access study materials',
            'icon': 'fas fa-file-alt',
            'color': 'secondary',
            'url': 'notes.index'
        }
    }
    
    return render_template('main/explore.html', title='Explore', categories=categories)

@bp.route('/search')
def search():
    """Global search functionality"""
    query = request.args.get('q', '').strip()
    if not query:
        return render_template('main/search.html', title='Search', query=query)
    
    # Search across different models
    items = Item.query.filter(
        Item.title.contains(query) | 
        Item.description.contains(query)
    ).filter_by(is_available=True).limit(10).all()
    
    books = Book.query.filter(
        Book.title.contains(query) | 
        Book.author.contains(query) |
        Book.subject.contains(query)
    ).filter_by(is_available=True).limit(10).all()
    
    notes = Note.query.filter(
        Note.title.contains(query) |
        Note.subject.contains(query) |
        Note.topic.contains(query)
    ).filter_by(is_public=True).limit(10).all()
    
    users = User.query.filter(
        User.first_name.contains(query) |
        User.last_name.contains(query) |
        User.username.contains(query)
    ).filter_by(is_active=True).limit(5).all()
    
    results = {
        'items': items,
        'books': books,
        'notes': notes,
        'users': users,
        'total': len(items) + len(books) + len(notes) + len(users)
    }
    
    return render_template('main/search.html', 
                         title=f'Search: {query}', 
                         query=query,
                         results=results)

@bp.route('/api/stats')
def api_stats():
    """API endpoint for real-time statistics"""
    stats = {
        'users': User.query.filter_by(is_active=True).count(),
        'items': Item.query.filter_by(is_available=True).count(),
        'books': Book.query.filter_by(is_available=True).count(),
        'notes': Note.query.filter_by(is_public=True).count(),
        'volunteers': Volunteer.query.filter_by(status='active').count()
    }
    return jsonify(stats)

@bp.route('/about')
def about():
    """About page"""
    return render_template('main/about.html', title='About CampusConnect')

@bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('main/contact.html', title='Contact Us')

@bp.route('/privacy')
def privacy():
    """Privacy policy page"""
    return render_template('main/privacy.html', title='Privacy Policy')

@bp.route('/terms')
def terms():
    """Terms of service page"""
    return render_template('main/terms.html', title='Terms of Service')

# Error handlers
@bp.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@bp.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('errors/500.html'), 500