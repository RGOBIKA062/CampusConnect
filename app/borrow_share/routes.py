from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.borrow_share import bp
from app.models import Item, BorrowRequest, User, Rating, Notification
from app import db
from datetime import datetime, timedelta
from sqlalchemy import or_, func, desc
import json

@bp.route('/')
@bp.route('/index')
def index():
    """🎯 Extraordinary Borrow & Share Hub with Smart Features"""
    # Get search parameters
    search_query = request.args.get('search', '')
    category = request.args.get('category', '')
    condition = request.args.get('condition', '')
    location = request.args.get('location', '')
    sort_by = request.args.get('sort', 'newest')
    
    # Base query for available items
    query = Item.query.filter_by(is_available=True)
    
    # Apply search filters
    if search_query:
        query = query.filter(or_(
            Item.title.contains(search_query),
            Item.description.contains(search_query),
            Item.brand.contains(search_query)
        ))
    
    if category:
        query = query.filter_by(category=category)
    
    if condition:
        query = query.filter_by(condition=condition)
    
    if location:
        query = query.filter(Item.pickup_location.contains(location))
    
    # Apply sorting
    if sort_by == 'newest':
        query = query.order_by(desc(Item.date_posted))
    elif sort_by == 'popular':
        query = query.order_by(desc(Item.id))  # This could be enhanced with actual popularity metrics
    elif sort_by == 'rating':
        query = query.order_by(desc(Item.id))  # This could be enhanced with average rating
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    items = query.paginate(page=page, per_page=12, error_out=False)
    
    # Get categories for filter dropdown
    categories = db.session.query(Item.category).distinct().all()
    categories = [cat[0] for cat in categories if cat[0]]
    
    # Get featured items (most popular or newest)
    featured_items = Item.query.filter_by(is_available=True).order_by(desc(Item.date_posted)).limit(3).all()
    
    # Stats for the page
    stats = {
        'total_items': Item.query.filter_by(is_available=True).count(),
        'active_borrows': BorrowRequest.query.filter_by(status='active').count(),
        'total_users': User.query.count()
    }
    
    return render_template('borrow_share/index.html', 
                         title='🎯 Borrow & Share Hub',
                         items=items,
                         featured_items=featured_items,
                         categories=categories,
                         stats=stats,
                         search_query=search_query,
                         selected_category=category,
                         selected_condition=condition,
                         selected_location=location,
                         sort_by=sort_by)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_item():
    """✨ Add Extraordinary Item with Smart Features"""
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category')
        subcategory = request.form.get('subcategory')
        condition = request.form.get('condition')
        brand = request.form.get('brand')
        model = request.form.get('model')
        estimated_value = request.form.get('estimated_value', type=float)
        max_borrow_days = request.form.get('max_borrow_days', type=int, default=7)
        deposit_amount = request.form.get('deposit_amount', type=float, default=0.0)
        pickup_location = request.form.get('pickup_location')
        is_delivery_available = 'delivery_available' in request.form
        delivery_radius = request.form.get('delivery_radius', type=float, default=0.0)
        
        # Create new item
        item = Item(
            title=title,
            description=description,
            category=category,
            subcategory=subcategory,
            condition=condition,
            brand=brand,
            model=model,
            estimated_value=estimated_value,
            max_borrow_days=max_borrow_days,
            deposit_amount=deposit_amount,
            pickup_location=pickup_location,
            is_delivery_available=is_delivery_available,
            delivery_radius=delivery_radius,
            owner_id=current_user.id
        )
        
        try:
            db.session.add(item)
            db.session.commit()
            flash('🎉 Item added successfully! It\'s now available for borrowing.', 'success')
            return redirect(url_for('borrow_share.view_item', id=item.id))
        except Exception as e:
            db.session.rollback()
            flash('❌ Error adding item. Please try again.', 'error')
    
    # Get categories for the form
    categories = [
        'Electronics', 'Books & Study Material', 'Sports & Fitness', 
        'Musical Instruments', 'Tools & Equipment', 'Clothing & Accessories',
        'Home & Living', 'Transportation', 'Art & Craft', 'Other'
    ]
    
    return render_template('borrow_share/add_item.html', 
                         title='✨ Add Amazing Item',
                         categories=categories)

@bp.route('/item/<int:id>')
def view_item(id):
    """🔍 Extraordinary Item Details with Smart Recommendations"""
    item = Item.query.get_or_404(id)
    
    # Get similar items for recommendations
    similar_items = Item.query.filter(
        Item.category == item.category,
        Item.id != item.id,
        Item.is_available == True
    ).limit(4).all()
    
    # Get item ratings and reviews
    ratings = Rating.query.filter_by(item_id=id).order_by(desc(Rating.date_created)).all()
    avg_rating = db.session.query(func.avg(Rating.rating)).filter_by(item_id=id).scalar()
    
    # Check if current user can borrow this item
    can_borrow = (current_user.is_authenticated and 
                 current_user.id != item.owner_id and 
                 item.is_available and 
                 not item.is_currently_borrowed())
    
    # Check if user has pending request
    pending_request = None
    if current_user.is_authenticated:
        pending_request = BorrowRequest.query.filter_by(
            item_id=id, 
            borrower_id=current_user.id, 
            status='pending'
        ).first()
    
    return render_template('borrow_share/item_detail.html',
                         title=f'🔍 {item.title}',
                         item=item,
                         similar_items=similar_items,
                         ratings=ratings,
                         avg_rating=avg_rating,
                         can_borrow=can_borrow,
                         pending_request=pending_request)

@bp.route('/borrow/<int:item_id>', methods=['POST'])
@login_required
def borrow_item(item_id):
    """🚀 Smart Borrowing System with Notifications"""
    item = Item.query.get_or_404(item_id)
    
    # Validation checks
    if item.owner_id == current_user.id:
        return jsonify({'success': False, 'message': '❌ You cannot borrow your own item!'})
    
    if not item.is_available:
        return jsonify({'success': False, 'message': '❌ Item is not available for borrowing!'})
    
    if item.is_currently_borrowed():
        return jsonify({'success': False, 'message': '❌ Item is currently borrowed by someone else!'})
    
    # Check for existing pending request
    existing_request = BorrowRequest.query.filter_by(
        item_id=item_id,
        borrower_id=current_user.id,
        status='pending'
    ).first()
    
    if existing_request:
        return jsonify({'success': False, 'message': '⏳ You already have a pending request for this item!'})
    
    # Get borrow details from request
    borrow_days = request.json.get('borrow_days', 7)
    message = request.json.get('message', '')
    
    # Validate borrow days
    if borrow_days > item.max_borrow_days:
        return jsonify({'success': False, 'message': f'❌ Maximum borrowing period is {item.max_borrow_days} days!'})
    
    # Create borrow request
    borrow_request = BorrowRequest(
        item_id=item_id,
        borrower_id=current_user.id,
        owner_id=item.owner_id,
        borrow_days=borrow_days,
        message=message,
        status='pending'
    )
    
    try:
        db.session.add(borrow_request)
        
        # Create notification for item owner
        notification = Notification(
            recipient_id=item.owner_id,
            sender_id=current_user.id,
            title='📬 New Borrow Request',
            message=f'{current_user.get_full_name()} wants to borrow your "{item.title}"',
            notification_type='borrow_request',
            data={'item_id': item_id, 'request_id': borrow_request.id}
        )
        db.session.add(notification)
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': '🎉 Borrow request sent successfully! The owner will be notified.',
            'request_id': borrow_request.id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': '❌ Error sending request. Please try again.'})

@bp.route('/my-items')
@login_required  
def my_items():
    """📋 User's Item Management Hub"""
    # Get user's items with statistics
    items = current_user.items.order_by(desc(Item.date_posted)).all()
    
    # Get borrow requests for user's items
    borrow_requests = BorrowRequest.query.join(Item).filter(
        Item.owner_id == current_user.id
    ).order_by(desc(BorrowRequest.request_date)).all()
    
    # Get items currently borrowed by user
    borrowed_items = current_user.borrowed_items.filter_by(status='active').all()
    
    # Statistics
    stats = {
        'total_items': len(items),
        'available_items': len([i for i in items if i.is_available]),
        'borrowed_out': len([i for i in items if i.is_currently_borrowed()]),
        'pending_requests': len([r for r in borrow_requests if r.status == 'pending']),
        'items_borrowed': len(borrowed_items)
    }
    
    return render_template('borrow_share/my_items.html',
                         title='📋 My Items Dashboard',
                         items=items,
                         borrow_requests=borrow_requests,
                         borrowed_items=borrowed_items,
                         stats=stats)

@bp.route('/api/search')
def api_search():
    """🔍 Advanced AJAX Search API"""
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    
    # Build search query
    search_query = Item.query.filter_by(is_available=True)
    
    if query:
        search_query = search_query.filter(or_(
            Item.title.contains(query),
            Item.description.contains(query),
            Item.brand.contains(query)
        ))
    
    if category:
        search_query = search_query.filter_by(category=category)
    
    items = search_query.limit(10).all()
    
    # Format response
    results = []
    for item in items:
        results.append({
            'id': item.id,
            'title': item.title,
            'category': item.category,
            'condition': item.condition,
            'owner': item.owner.get_full_name(),
            'location': item.pickup_location,
            'url': url_for('borrow_share.view_item', id=item.id)
        })
    
    return jsonify(results)