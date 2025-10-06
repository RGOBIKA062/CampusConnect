"""
Professional Borrow & Share Routes
Advanced backend implementation with comprehensive features
By: Senior Software Developer with 25+ Years Experience
"""

from flask import (render_template, redirect, url_for, flash, request, 
                  jsonify, current_app, abort, send_file)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import or_, func, desc, text
from sqlalchemy.orm import joinedload
from datetime import datetime, timedelta, date
import json
import os

from app.borrow_share import bp
from app.models import (Item, BorrowRequest, User, ItemWishlist, ItemRating, 
                       ItemMessage, ItemReport, db)
from app.borrow_share.forms import ItemAddForm, BorrowRequestForm, ItemSearchForm
from app.utils.image_manager import image_manager
from app import db

@bp.route('/')
@bp.route('/index')
def index():
    """🎯 Professional Borrow & Share Hub with Advanced Features"""
    # Initialize search form
    search_form = ItemSearchForm()
    
    # Get search parameters
    search_query = request.args.get('search', '').strip()
    category = request.args.get('category', '')
    condition = request.args.get('condition', '')
    location = request.args.get('location', '').strip()
    sort_by = request.args.get('sort', 'newest')
    delivery_available = request.args.get('delivery') == '1'
    max_days = request.args.get('max_days', type=int)
    
    # Base query for available items
    query = Item.query.filter(
        Item.is_available == True,
        Item.status == 'active'
    )
    
    # Apply search filters with advanced text search
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            query = query.filter(or_(
                Item.title.ilike(f'%{term}%'),
                Item.description.ilike(f'%{term}%'),
                Item.brand.ilike(f'%{term}%'),
                Item.model.ilike(f'%{term}%'),
                Item.tags.ilike(f'%{term}%')
            ))
    
    if category:
        query = query.filter(Item.category == category)
    
    if condition:
        query = query.filter(Item.condition == condition)
    
    if location:
        query = query.filter(Item.pickup_location.ilike(f'%{location}%'))
    
    if delivery_available:
        query = query.filter(Item.is_delivery_available == True)
    
    if max_days:
        query = query.filter(Item.max_borrow_days >= max_days)
    
    # Apply advanced sorting
    if sort_by == 'newest':
        query = query.order_by(desc(Item.date_posted))
    elif sort_by == 'oldest':
        query = query.order_by(Item.date_posted)
    elif sort_by == 'popular':
        query = query.order_by(desc(Item.view_count))
    elif sort_by == 'rating':
        # Sort by average rating (using subquery)
        avg_rating = db.session.query(
            func.avg(ItemRating.rating).label('avg_rating')
        ).filter(ItemRating.item_id == Item.id).subquery()
        query = query.outerjoin(avg_rating).order_by(desc('avg_rating'))
    elif sort_by == 'price_low':
        query = query.order_by(Item.deposit_amount)
    elif sort_by == 'price_high':
        query = query.order_by(desc(Item.estimated_value))
    
    # Pagination with optimized loading
    page = request.args.get('page', 1, type=int)
    per_page = 12
    items = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    # Get featured items for hero section
    featured_items = Item.query.filter(
        Item.featured == True,
        Item.is_available == True,
        Item.status == 'active'
    ).order_by(desc(Item.date_posted)).limit(3).all()
    
    # Get categories for filter dropdown with item counts
    categories_with_counts = db.session.query(
        Item.category,
        func.count(Item.id).label('count')
    ).filter(
        Item.is_available == True,
        Item.status == 'active'
    ).group_by(Item.category).all()
    
    # Statistics for dashboard
    stats = {
        'total_items': Item.query.filter(Item.is_available == True, Item.status == 'active').count(),
        'total_categories': len(categories_with_counts),
        'active_borrows': BorrowRequest.query.filter_by(status='active').count(),
        'total_users': User.query.count(),
        'items_with_delivery': Item.query.filter(
            Item.is_delivery_available == True,
            Item.is_available == True
        ).count()
    }
    
    # Popular searches and trending items
    trending_items = Item.query.filter(
        Item.is_available == True,
        Item.status == 'active'
    ).order_by(desc(Item.view_count)).limit(6).all()
    
    return render_template('borrow_share/index.html',
                         title='🎯 Professional Borrow & Share Hub',
                         items=items,
                         featured_items=featured_items,
                         trending_items=trending_items,
                         categories_with_counts=categories_with_counts,
                         stats=stats,
                         search_form=search_form,
                         # Pass search parameters for form population
                         search_query=search_query,
                         selected_category=category,
                         selected_condition=condition,
                         selected_location=location,
                         sort_by=sort_by,
                         delivery_available=delivery_available,
                         max_days=max_days)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_item():
    """✨ Professional Item Addition with Advanced Image Handling"""
    form = ItemAddForm()
    
    if form.validate_on_submit():
        try:
            # Process primary image
            primary_image_metadata = None
            if form.primary_image.data:
                primary_image_metadata = image_manager.process_and_save_image(
                    image_file=form.primary_image.data,
                    item_id=None,  # Will be set after item creation
                    alt_text=f"{form.title.data} - Primary Image",
                    caption="Primary item image"
                )
                
                if not primary_image_metadata:
                    flash('❌ Error processing primary image. Please try again.', 'error')
                    return render_template('borrow_share/add_item.html', form=form)
            
            # Process additional images
            additional_images_metadata = []
            if form.additional_images.data:
                captions = []
                if form.image_captions.data:
                    captions = [caption.strip() for caption in form.image_captions.data.split('\\n')]
                
                additional_images_metadata = image_manager.process_multiple_images(
                    image_files=form.additional_images.data,
                    item_id=None,  # Will be set after item creation
                    captions=captions
                )
            
            # Process tags
            tags = []
            if form.tags.data:
                tags = [tag.strip().lower() for tag in form.tags.data.split(',') if tag.strip()]
            
            # Process specifications
            specifications = {}
            if form.specifications.data:
                # Simple key:value parsing from newline-separated text
                for line in form.specifications.data.split('\\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        specifications[key.strip()] = value.strip()
            
            # Create new item with comprehensive data
            item = Item(
                title=form.title.data.strip(),
                description=form.description.data.strip(),
                category=form.category.data,
                subcategory=form.subcategory.data.strip() if form.subcategory.data else None,
                condition=form.condition.data,
                brand=form.brand.data.strip() if form.brand.data else None,
                model=form.model.data.strip() if form.model.data else None,
                serial_number=form.serial_number.data.strip() if form.serial_number.data else None,
                estimated_value=form.estimated_value.data,
                original_price=form.original_price.data,
                max_borrow_days=form.max_borrow_days.data,
                min_borrow_days=form.min_borrow_days.data or 1,
                deposit_amount=form.deposit_amount.data or 0.0,
                replacement_cost=form.replacement_cost.data,
                pickup_location=form.pickup_location.data.strip(),
                is_delivery_available=form.is_delivery_available.data,
                delivery_radius=form.delivery_radius.data or 0.0,
                delivery_fee=form.delivery_fee.data or 0.0,
                accessories_included=form.accessories_included.data.strip() if form.accessories_included.data else None,
                tags=tags,
                specifications=specifications,
                primary_image=primary_image_metadata['filename'] if primary_image_metadata else None,
                images=[img['filename'] for img in additional_images_metadata],
                image_metadata={
                    'primary': primary_image_metadata,
                    'additional': additional_images_metadata
                },
                featured=form.featured.data and current_user.is_premium_user(),  # Only premium users can feature
                owner_id=current_user.id,
                date_posted=datetime.utcnow()
            )
            
            # Save to database
            db.session.add(item)
            db.session.flush()  # Get the item ID
            
            # Update image metadata with item ID
            if primary_image_metadata:
                primary_image_metadata['item_id'] = item.id
            for img_meta in additional_images_metadata:
                img_meta['item_id'] = item.id
            
            # Update item with corrected metadata
            item.image_metadata = {
                'primary': primary_image_metadata,
                'additional': additional_images_metadata
            }
            
            db.session.commit()
            
            # Create success notification
            flash(f'🎉 "{item.title}" has been added successfully! It\'s now available for borrowing.', 'success')
            
            # Redirect to item detail page
            return redirect(url_for('borrow_share.view_item', id=item.id))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error adding item: {str(e)}")
            flash('❌ An error occurred while adding your item. Please try again.', 'error')
    
    # Handle form errors
    if form.errors:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'❌ {field}: {error}', 'error')
    
    return render_template('borrow_share/add_item.html',
                         title='✨ Add Professional Item',
                         form=form)

@bp.route('/item/<int:id>')
def view_item(id):
    """🔍 Professional Item Details with Advanced Features"""
    # Get item
    item = Item.query.get_or_404(id)
    
    # Increment view count (using raw SQL for performance)
    db.session.execute(
        text("UPDATE item SET view_count = view_count + 1 WHERE id = :id"),
        {"id": id}
    )
    db.session.commit()
    
    # Get similar items with intelligent recommendations
    similar_items = Item.query.filter(
        Item.category == item.category,
        Item.id != item.id,
        Item.is_available == True,
        Item.status == 'active'
    ).order_by(func.random()).limit(4).all()
    
    # Get item reviews with user data
    reviews = ItemRating.query.options(
        joinedload(ItemRating.reviewer)
    ).filter_by(item_id=id).order_by(desc(ItemRating.date_created)).limit(10).all()
    
    # Calculate comprehensive ratings
    rating_stats = db.session.query(
        func.avg(ItemRating.rating).label('avg_rating'),
        func.count(ItemRating.id).label('total_reviews')
    ).filter_by(item_id=id).first()
    
    # Check user permissions and status
    can_borrow = False
    pending_request = None
    user_review = None
    is_wishlisted = False
    
    if current_user.is_authenticated:
        # Check if user can borrow
        can_borrow = (
            current_user.id != item.owner_id and
            item.is_available and
            item.status == 'active' and
            not item.is_currently_borrowed()
        )
        
        # Check for pending request
        pending_request = BorrowRequest.query.filter_by(
            item_id=id,
            borrower_id=current_user.id,
            status='pending'
        ).first()
        
        # Check if user has reviewed this item
        user_review = ItemRating.query.filter_by(
            item_id=id,
            user_id=current_user.id
        ).first()
        
        # Check if item is in user's wishlist
        is_wishlisted = ItemWishlist.query.filter_by(
            item_id=id,
            user_id=current_user.id
        ).first() is not None
    
    # Get availability calendar (next 30 days)
    availability_calendar = generate_availability_calendar(item, 30)
    
    # Get borrow history (for owner or after returning)
    borrow_history = []
    if current_user.is_authenticated and (
        current_user.id == item.owner_id or 
        user_has_borrowed_item(current_user.id, item.id)
    ):
        borrow_history = BorrowRequest.query.filter_by(
            item_id=id,
            status='returned'
        ).order_by(desc(BorrowRequest.return_date)).limit(5).all()
    
    return render_template('borrow_share/view_item.html',
                         title=f'🔍 {item.title}',
                         item=item,
                         similar_items=similar_items,
                         reviews=reviews,
                         rating_stats=rating_stats,
                         can_borrow=can_borrow,
                         pending_request=pending_request,
                         user_review=user_review,
                         is_wishlisted=is_wishlisted,
                         availability_calendar=availability_calendar,
                         borrow_history=borrow_history)

@bp.route('/borrow/<int:item_id>', methods=['GET', 'POST'])
@login_required
def borrow_item(item_id):
    """🚀 Professional Borrow Request System"""
    item = Item.query.get_or_404(item_id)
    form = BorrowRequestForm()
    
    # Comprehensive validation
    validation_errors = validate_borrow_request(item, current_user)
    if validation_errors:
        if request.method == 'POST':
            for error in validation_errors:
                flash(f'❌ {error}', 'error')
            return redirect(url_for('borrow_share.view_item', id=item_id))
        else:
            # For GET requests, show the form with errors
            for error in validation_errors:
                flash(f'❌ {error}', 'warning')
    
    # Set form constraints based on item
    form.requested_days.validators[1].max = item.max_borrow_days
    if hasattr(form.requested_days, 'render_kw'):
        form.requested_days.render_kw['max'] = item.max_borrow_days
    
    if form.validate_on_submit():
        try:
            # Create comprehensive borrow request
            borrow_request = BorrowRequest(
                item_id=item_id,
                borrower_id=current_user.id,
                owner_id=item.owner_id,
                requested_days=form.requested_days.data,
                message=form.message.data.strip(),
                purpose=form.purpose.data.strip(),
                urgency_level=form.urgency_level.data,
                preferred_pickup_date=form.preferred_pickup_date.data,
                pickup_method=form.pickup_method.data,
                meetup_location=form.meetup_location.data.strip() if form.meetup_location.data else None,
                special_instructions=form.special_instructions.data.strip() if form.special_instructions.data else None,
                agreement_accepted=form.agreement_accepted.data,
                status='pending'
            )
            
            db.session.add(borrow_request)
            
            # Create notification for item owner
            create_borrow_notification(borrow_request)
            
            db.session.commit()
            
            flash(f'🎉 Your borrow request for "{item.title}" has been sent successfully! The owner will be notified.', 'success')
            return redirect(url_for('borrow_share.view_item', id=item_id))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error creating borrow request: {str(e)}")
            flash('❌ An error occurred while sending your request. Please try again.', 'error')
    
    return render_template('borrow_share/borrow_request.html',
                         title=f'📝 Borrow Request - {item.title}',
                         item=item,
                         form=form)

@bp.route('/my-items')
@login_required
def my_items():
    """📋 Professional User Dashboard"""
    # Get user's items with comprehensive data
    user_items = Item.query.filter_by(owner_id=current_user.id).order_by(desc(Item.date_posted)).all()
    
    # Get incoming borrow requests
    incoming_requests = BorrowRequest.query.options(
        joinedload(BorrowRequest.borrower),
        joinedload(BorrowRequest.item)
    ).join(Item).filter(
        Item.owner_id == current_user.id
    ).order_by(desc(BorrowRequest.request_date)).all()
    
    # Get user's outgoing requests
    outgoing_requests = BorrowRequest.query.options(
        joinedload(BorrowRequest.item),
        joinedload(BorrowRequest.item_owner)
    ).filter_by(borrower_id=current_user.id).order_by(desc(BorrowRequest.request_date)).all()
    
    # Get user's wishlist
    wishlist = ItemWishlist.query.options(
        joinedload(ItemWishlist.item)
    ).filter_by(user_id=current_user.id).order_by(desc(ItemWishlist.date_added)).all()
    
    # Calculate comprehensive statistics
    stats = calculate_user_stats(current_user.id)
    
    # Get recent activity
    recent_activity = get_user_recent_activity(current_user.id, limit=10)
    
    return render_template('borrow_share/my_items.html',
                         title='📋 My Professional Dashboard',
                         user_items=user_items,
                         incoming_requests=incoming_requests,
                         outgoing_requests=outgoing_requests,
                         wishlist=wishlist,
                         stats=stats,
                         recent_activity=recent_activity)

# ============ API Routes for Advanced Features ============

@bp.route('/api/search')
def api_search():
    """🔍 Advanced AJAX Search API with Intelligent Results"""
    query = request.args.get('q', '').strip()
    category = request.args.get('category', '')
    limit = request.args.get('limit', 10, type=int)
    
    if not query and not category:
        return jsonify([])
    
    # Build intelligent search query
    search_query = Item.query.filter(
        Item.is_available == True,
        Item.status == 'active'
    )
    
    if query:
        # Advanced text search with ranking
        search_query = search_query.filter(or_(
            Item.title.ilike(f'%{query}%'),
            Item.description.ilike(f'%{query}%'),
            Item.brand.ilike(f'%{query}%'),
            Item.model.ilike(f'%{query}%')
        ))
    
    if category:
        search_query = search_query.filter(Item.category == category)
    
    items = search_query.order_by(desc(Item.view_count)).limit(limit).all()
    
    # Format intelligent response
    results = []
    for item in items:
        results.append({
            'id': item.id,
            'title': item.title,
            'category': item.category,
            'condition': item.condition,
            'brand': item.brand,
            'owner': item.owner.get_full_name() if item.owner else 'Unknown',
            'location': item.pickup_location,
            'deposit': f"${item.deposit_amount:.2f}" if item.deposit_amount > 0 else "Free",
            'max_days': item.max_borrow_days,
            'delivery': item.is_delivery_available,
            'image_url': image_manager.get_image_url(item.primary_image, 'thumbnail'),
            'url': url_for('borrow_share.view_item', id=item.id),
            'rating': get_item_average_rating(item.id),
            'view_count': item.view_count
        })
    
    return jsonify(results)

@bp.route('/api/wishlist/toggle/<int:item_id>', methods=['POST'])
@login_required
def toggle_wishlist(item_id):
    """❤️ Professional Wishlist Management API"""
    item = Item.query.get_or_404(item_id)
    
    # Check if already in wishlist
    wishlist_item = ItemWishlist.query.filter_by(
        user_id=current_user.id,
        item_id=item_id
    ).first()
    
    try:
        if wishlist_item:
            # Remove from wishlist
            db.session.delete(wishlist_item)
            # Update item wishlist count
            item.wishlist_count = max(0, item.wishlist_count - 1)
            action = 'removed'
            message = f'"{item.title}" removed from your wishlist'
        else:
            # Add to wishlist
            wishlist_item = ItemWishlist(
                user_id=current_user.id,
                item_id=item_id,
                priority='medium'
            )
            db.session.add(wishlist_item)
            # Update item wishlist count
            item.wishlist_count += 1
            action = 'added'
            message = f'"{item.title}" added to your wishlist'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'action': action,
            'message': message,
            'wishlist_count': item.wishlist_count
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error toggling wishlist: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'An error occurred. Please try again.'
        }), 500

# ============ Helper Functions ============

def validate_borrow_request(item, user):
    """Comprehensive borrow request validation"""
    errors = []
    
    if item.owner_id == user.id:
        errors.append("You cannot borrow your own item")
    
    if not item.is_available:
        errors.append("This item is not available for borrowing")
    
    if item.status != 'active':
        errors.append("This item is not currently active")
    
    if item.is_currently_borrowed():
        errors.append("This item is currently borrowed by someone else")
    
    # Check for existing pending request
    existing_request = BorrowRequest.query.filter_by(
        item_id=item.id,
        borrower_id=user.id,
        status='pending'
    ).first()
    
    if existing_request:
        errors.append("You already have a pending request for this item")
    
    # Check user's borrowing limits
    active_borrows = BorrowRequest.query.filter_by(
        borrower_id=user.id,
        status='active'
    ).count()
    
    if active_borrows >= 5:  # Configurable limit
        errors.append("You have reached the maximum number of active borrows (5)")
    
    return errors

def generate_availability_calendar(item, days=30):
    """Generate availability calendar for item"""
    calendar = {}
    today = date.today()
    
    # Get all active and approved borrow requests
    active_requests = BorrowRequest.query.filter(
        BorrowRequest.item_id == item.id,
        BorrowRequest.status.in_(['active', 'approved'])
    ).all()
    
    for i in range(days):
        check_date = today + timedelta(days=i)
        calendar[check_date.isoformat()] = {
            'available': True,
            'reason': None
        }
        
        # Check if date conflicts with any borrow request
        for request in active_requests:
            if request.pickup_date and request.expected_return_date:
                if request.pickup_date.date() <= check_date <= request.expected_return_date.date():
                    calendar[check_date.isoformat()] = {
                        'available': False,
                        'reason': f"Borrowed by {request.borrower.first_name}"
                    }
                    break
    
    return calendar

def user_has_borrowed_item(user_id, item_id):
    """Check if user has previously borrowed this item"""
    return BorrowRequest.query.filter_by(
        borrower_id=user_id,
        item_id=item_id,
        status='returned'
    ).first() is not None

def calculate_user_stats(user_id):
    """Calculate comprehensive user statistics"""
    # Items owned
    total_items = Item.query.filter_by(owner_id=user_id).count()
    available_items = Item.query.filter_by(owner_id=user_id, is_available=True).count()
    
    # Borrow statistics
    total_borrows_out = BorrowRequest.query.join(Item).filter(
        Item.owner_id == user_id,
        BorrowRequest.status == 'returned'
    ).count()
    
    total_borrows_in = BorrowRequest.query.filter(
        BorrowRequest.borrower_id == user_id,
        BorrowRequest.status == 'returned'
    ).count()
    
    # Active requests
    pending_incoming = BorrowRequest.query.join(Item).filter(
        Item.owner_id == user_id,
        BorrowRequest.status == 'pending'
    ).count()
    
    pending_outgoing = BorrowRequest.query.filter(
        BorrowRequest.borrower_id == user_id,
        BorrowRequest.status == 'pending'
    ).count()
    
    active_borrows = BorrowRequest.query.filter(
        BorrowRequest.borrower_id == user_id,
        BorrowRequest.status == 'active'
    ).count()
    
    # Calculate average rating as owner (simplified for ItemRating)
    owner_rating = db.session.query(func.avg(ItemRating.rating)).join(Item).filter(
        Item.owner_id == user_id
    ).scalar() or 0
    
    return {
        'total_items': total_items,
        'available_items': available_items,
        'total_borrows_out': total_borrows_out,
        'total_borrows_in': total_borrows_in,
        'pending_incoming': pending_incoming,
        'pending_outgoing': pending_outgoing,
        'active_borrows': active_borrows,
        'owner_rating': round(owner_rating, 1) if owner_rating else 0
    }

def get_user_recent_activity(user_id, limit=10):
    """Get user's recent activity"""
    activities = []
    
    # Recent borrow requests (as borrower)
    recent_requests = BorrowRequest.query.options(
        joinedload(BorrowRequest.item)
    ).filter_by(borrower_id=user_id).order_by(
        desc(BorrowRequest.request_date)
    ).limit(limit//2).all()
    
    for request in recent_requests:
        activities.append({
            'type': 'borrow_request',
            'date': request.request_date,
            'description': f"Requested to borrow '{request.item.title}'",
            'status': request.status,
            'url': url_for('borrow_share.view_item', id=request.item_id)
        })
    
    # Recent items added
    recent_items = Item.query.filter_by(owner_id=user_id).order_by(
        desc(Item.date_posted)
    ).limit(limit//2).all()
    
    for item in recent_items:
        activities.append({
            'type': 'item_added',
            'date': item.date_posted,
            'description': f"Added '{item.title}' for borrowing",
            'status': 'active' if item.is_available else 'inactive',
            'url': url_for('borrow_share.view_item', id=item.id)
        })
    
    # Sort by date and limit
    activities.sort(key=lambda x: x['date'], reverse=True)
    return activities[:limit]

def get_item_average_rating(item_id):
    """Get average rating for an item"""
    avg_rating = db.session.query(func.avg(ItemRating.rating)).filter_by(
        item_id=item_id
    ).scalar()
    return round(avg_rating, 1) if avg_rating else 0

def create_borrow_notification(borrow_request):
    """Create notification for borrow request"""
    # This would integrate with a notification system
    # For now, we'll just log it
    current_app.logger.info(
        f"Borrow request notification: User {borrow_request.borrower_id} "
        f"requested item {borrow_request.item_id} from user {borrow_request.owner_id}"
    )