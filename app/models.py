from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, event, func
import secrets
import string

# Association tables for many-to-many relationships
user_followers = db.Table('user_followers',
    db.Column('follower_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('followed_id', db.Integer, db.ForeignKey('user.id'), primary_key=True)
)

book_wishlist = db.Table('book_wishlist',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('book_id', db.Integer, db.ForeignKey('book.id'), primary_key=True),
    db.Column('added_date', db.DateTime, default=datetime.utcnow)
)

note_favorites = db.Table('note_favorites',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('note_id', db.Integer, db.ForeignKey('note.id'), primary_key=True),
    db.Column('added_date', db.DateTime, default=datetime.utcnow)
)

volunteer_skills = db.Table('volunteer_skills',
    db.Column('volunteer_id', db.Integer, db.ForeignKey('volunteer.id'), primary_key=True),
    db.Column('skill_id', db.Integer, db.ForeignKey('skill.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    """Enhanced User model with comprehensive features"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Personal Information
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(15))
    bio = db.Column(db.Text)
    profile_image = db.Column(db.String(200), default='default-avatar.png')
    
    # Academic Information
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    course = db.Column(db.String(100))
    year_of_study = db.Column(db.Integer)
    department = db.Column(db.String(100))
    
    # Accommodation Type
    is_hosteller = db.Column(db.Boolean, default=False)
    hostel_name = db.Column(db.String(100))
    room_number = db.Column(db.String(20))
    
    # Account Information
    is_verified = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    date_joined = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Reputation and Ratings
    reputation_score = db.Column(db.Float, default=5.0)
    total_ratings = db.Column(db.Integer, default=0)
    
    # Privacy Settings
    show_email = db.Column(db.Boolean, default=False)
    show_phone = db.Column(db.Boolean, default=False)
    
    # Social Features
    followed = db.relationship(
        'User', secondary=user_followers,
        primaryjoin=(user_followers.c.follower_id == id),
        secondaryjoin=(user_followers.c.followed_id == id),
        backref=db.backref('followers', lazy='dynamic'), lazy='dynamic'
    )
    
    # Relationships
    items = db.relationship('Item', foreign_keys='Item.owner_id', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    borrowed_items = db.relationship('BorrowRequest', foreign_keys='BorrowRequest.borrower_id', 
                                   backref='borrower', lazy='dynamic')
    lent_items = db.relationship('BorrowRequest', foreign_keys='BorrowRequest.owner_id', 
                               backref='item_owner', lazy='dynamic')
    lost_items = db.relationship('LostFoundItem', foreign_keys='LostFoundItem.reporter_id', 
                                backref='reporter', lazy='dynamic')
    volunteer_profile = db.relationship('Volunteer', foreign_keys='Volunteer.user_id', uselist=False, backref='user')
    books_selling = db.relationship('Book', foreign_keys='Book.seller_id', backref='seller', lazy='dynamic')
    books_bought = db.relationship('Book', foreign_keys='Book.buyer_id', backref='buyer', lazy='dynamic')
    book_wishlist = db.relationship('Book', secondary=book_wishlist, 
                                  backref=db.backref('wishlisted_by', lazy='dynamic'))
    notes = db.relationship('Note', foreign_keys='Note.author_id', backref='author', lazy='dynamic')
    favorite_notes = db.relationship('Note', secondary=note_favorites,
                                   backref=db.backref('favorited_by', lazy='dynamic'))
    ratings_given = db.relationship('Rating', foreign_keys='Rating.rater_id', 
                                  backref='rater', lazy='dynamic')
    ratings_received = db.relationship('Rating', foreign_keys='Rating.rated_id', 
                                     backref='rated_user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def update_reputation(self):
        """Update user reputation based on ratings"""
        ratings = self.ratings_received.all()
        if ratings:
            self.reputation_score = sum(r.rating for r in ratings) / len(ratings)
            self.total_ratings = len(ratings)
        db.session.commit()
    
    def follow(self, user):
        if not self.is_following(user):
            self.followed.append(user)
    
    def unfollow(self, user):
        if self.is_following(user):
            self.followed.remove(user)
    
    def is_following(self, user):
        return self.followed.filter(user_followers.c.followed_id == user.id).count() > 0
    
    def is_premium_user(self):
        """Check if user has premium features (could be based on reputation, subscription, etc.)"""
        # For now, users with high reputation can feature items
        return self.reputation_score >= 4.5 and self.total_ratings >= 10
    
    def get_borrow_stats(self):
        """Get user's borrowing statistics"""
        return {
            'items_owned': self.items.count(),
            'items_borrowed': self.borrowed_items.filter_by(status='returned').count(),
            'active_borrows': self.borrowed_items.filter_by(status='active').count(),
            'pending_requests': self.borrowed_items.filter_by(status='pending').count(),
            'successful_borrows': self.borrowed_items.filter_by(status='returned').count()
        }
    
    def can_borrow_more(self, max_active=5):
        """Check if user can borrow more items"""
        active_count = self.borrowed_items.filter_by(status='active').count()
        return active_count < max_active
    
    def get_items_shared_count(self):
        """Get count of items shared by this user"""
        return self.items.filter_by(status='active').count()
    
    def get_average_rating(self):
        """Get average rating for this user"""
        if self.total_ratings == 0:
            return 0
        return self.reputation_score
    
    def __repr__(self):
        return f'<User {self.username}>'

class Item(db.Model):
    """Professional Item model for advanced borrow & share feature"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)
    subcategory = db.Column(db.String(50), index=True)
    
    # Item Details
    condition = db.Column(db.String(20), default='Good', index=True)  # Excellent, Good, Fair, Poor
    brand = db.Column(db.String(100), index=True)
    model = db.Column(db.String(100))
    serial_number = db.Column(db.String(100))
    purchase_date = db.Column(db.Date)
    estimated_value = db.Column(db.Float)
    original_price = db.Column(db.Float)
    
    # Advanced Features
    tags = db.Column(db.JSON)  # Store searchable tags
    specifications = db.Column(db.JSON)  # Store technical specs
    accessories_included = db.Column(db.Text)  # What comes with the item
    
    # Availability & Rules
    is_available = db.Column(db.Boolean, default=True, index=True)
    max_borrow_days = db.Column(db.Integer, default=7)
    min_borrow_days = db.Column(db.Integer, default=1)
    deposit_amount = db.Column(db.Float, default=0.0)
    replacement_cost = db.Column(db.Float)
    
    # Location & Delivery
    pickup_location = db.Column(db.String(200), index=True)
    is_delivery_available = db.Column(db.Boolean, default=False)
    delivery_radius = db.Column(db.Float, default=0.0)  # in km
    delivery_fee = db.Column(db.Float, default=0.0)
    
    # Professional Image Management
    primary_image = db.Column(db.String(255))  # Main display image
    images = db.Column(db.JSON)  # Array of additional image URLs
    image_metadata = db.Column(db.JSON)  # Store image info (alt text, captions, etc.)
    
    # Usage Statistics
    view_count = db.Column(db.Integer, default=0)
    borrow_count = db.Column(db.Integer, default=0)
    wishlist_count = db.Column(db.Integer, default=0)
    
    # Item Status
    status = db.Column(db.String(20), default='active')  # active, inactive, maintenance, retired
    featured = db.Column(db.Boolean, default=False)  # Featured items for homepage
    
    # Timestamps
    date_posted = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_borrowed = db.Column(db.DateTime)
    
    # Foreign Keys
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    
    # Relationships
    borrow_requests = db.relationship('BorrowRequest', backref='item', lazy='dynamic', 
                                    cascade='all, delete-orphan')
    reviews = db.relationship('ItemRating', backref='rated_item', lazy='dynamic',
                            cascade='all, delete-orphan')
    wishlist_entries = db.relationship('ItemWishlist', backref='item', lazy='dynamic',
                                     cascade='all, delete-orphan')
    messages = db.relationship('ItemMessage', backref='item', lazy='dynamic',
                             cascade='all, delete-orphan')
    reports = db.relationship('ItemReport', backref='item', lazy='dynamic',
                            cascade='all, delete-orphan')
    
    def get_average_rating(self):
        """Get average rating from reviews"""
        reviews = self.reviews.all()
        return sum(r.rating for r in reviews) / len(reviews) if reviews else 0.0
    
    def get_total_borrows(self):
        """Get total number of completed borrows"""
        return self.borrow_requests.filter_by(status='returned').count()
    
    def is_currently_borrowed(self):
        """Check if item is currently borrowed"""
        return self.borrow_requests.filter_by(status='active').first() is not None
    
    def get_primary_image_url(self, size='medium'):
        """Get URL for primary image"""
        from app.utils.image_manager import image_manager
        return image_manager.get_image_url(self.primary_image, size)
    
    @property
    def image_url(self):
        """Property to get primary image URL for template access"""
        return self.get_primary_image_url('medium')
    
    @property 
    def thumbnail_url(self):
        """Property to get thumbnail image URL for template access"""
        return self.get_primary_image_url('thumbnail')
    
    @property
    def has_image(self):
        """Check if item has a primary image"""
        return bool(self.primary_image)
    
    def get_condition_display(self):
        """Get formatted condition display"""
        condition_icons = {
            'Excellent': '✨ Excellent',
            'Good': '👍 Good', 
            'Fair': '⚠️ Fair',
            'Poor': '🔧 Poor'
        }
        return condition_icons.get(self.condition, self.condition)
    
    def get_specifications_dict(self):
        """Get specifications as dictionary"""
        if self.specifications:
            return self.specifications
        return {}
    
    def get_review_count(self):
        """Get number of reviews for this item"""
        return self.reviews.count()
    
    def get_average_rating(self):
        """Get average rating for this item"""
        if self.reviews.count() == 0:
            return 0
        return db.session.query(func.avg(ItemRating.rating)).filter_by(item_id=self.id).scalar() or 0
    
    def get_all_image_urls(self, size='medium'):
        """Get URLs for all images"""
        from app.utils.image_manager import image_manager
        urls = []
        if self.primary_image:
            urls.append(image_manager.get_image_url(self.primary_image, size))
        if self.images:
            for img in self.images:
                urls.append(image_manager.get_image_url(img, size))
        return urls
    
    def can_be_borrowed_by(self, user):
        """Check if item can be borrowed by specific user"""
        if not user or not user.is_authenticated:
            return False
        if user.id == self.owner_id:
            return False
        if not self.is_available or self.status != 'active':
            return False
        if self.is_currently_borrowed():
            return False
        return True
    
    def __repr__(self):
        return f'<Item {self.title}>'

class BorrowRequest(db.Model):
    """Professional Borrow Request Management System"""
    id = db.Column(db.Integer, primary_key=True)
    
    # Request Details
    message = db.Column(db.Text)
    requested_days = db.Column(db.Integer, nullable=False)
    urgency_level = db.Column(db.String(20), default='Normal', index=True)  # Low, Normal, High, Urgent
    purpose = db.Column(db.String(200))  # Why they need the item
    
    # Professional Features
    pickup_method = db.Column(db.String(20), default='pickup')  # pickup, delivery, meetup
    meetup_location = db.Column(db.String(200))  # For meetup option
    special_instructions = db.Column(db.Text)  # Special handling instructions
    agreement_accepted = db.Column(db.Boolean, default=False)  # Terms acceptance
    
    # Dates & Timeline
    request_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    preferred_pickup_date = db.Column(db.DateTime)
    approved_date = db.Column(db.DateTime)
    pickup_date = db.Column(db.DateTime)
    return_date = db.Column(db.DateTime)
    expected_return_date = db.Column(db.DateTime, index=True)
    
    # Financial
    deposit_paid = db.Column(db.Float, default=0.0)
    late_fee = db.Column(db.Float, default=0.0)
    damage_fee = db.Column(db.Float, default=0.0)
    
    # Status Management
    status = db.Column(db.String(20), default='pending', index=True)  # pending, approved, active, returned, rejected, overdue
    rejection_reason = db.Column(db.Text)  # Why request was rejected
    
    # Communication
    owner_notes = db.Column(db.Text)  # Notes from item owner
    borrower_notes = db.Column(db.Text)  # Notes from borrower
    
    # Foreign Keys
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False, index=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    
    def approve(self):
        self.status = 'approved'
        self.approved_date = datetime.utcnow()
        self.expected_return_date = self.pickup_date + timedelta(days=self.requested_days)
    
    def mark_picked_up(self):
        self.status = 'active'
        self.pickup_date = datetime.utcnow()
        self.item.is_available = False
    
    def mark_returned(self):
        self.status = 'returned'
        self.return_date = datetime.utcnow()
        self.item.is_available = True
    
    def is_overdue(self):
        if self.status == 'active' and self.expected_return_date:
            return datetime.utcnow() > self.expected_return_date
        return False
    
    def __repr__(self):
        return f'<BorrowRequest {self.id}>'

class ItemWishlist(db.Model):
    """Professional Wishlist System"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False, index=True)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    priority = db.Column(db.String(10), default='medium')  # low, medium, high
    notes = db.Column(db.Text)  # Personal notes about why they want it
    
    # Relationships - item relationship is defined via backref in Item model
    user = db.relationship('User', backref=db.backref('wishlisted_items', lazy='dynamic'))
    
    # Composite unique constraint
    __table_args__ = (db.UniqueConstraint('user_id', 'item_id', name='unique_user_item_wishlist'),)


class ItemCategory(db.Model):
    """Professional Category Management"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))  # Font Awesome icon class
    color = db.Column(db.String(7))  # Hex color code
    parent_id = db.Column(db.Integer, db.ForeignKey('item_category.id'))  # For subcategories
    
    # Category settings
    requires_deposit = db.Column(db.Boolean, default=False)
    max_borrow_days = db.Column(db.Integer, default=7)
    
    # Relationships
    children = db.relationship('ItemCategory', backref=db.backref('parent', remote_side=[id]))
    
    def __repr__(self):
        return f'<ItemCategory {self.name}>'

class ItemMessage(db.Model):
    """Professional Messaging System for Item Inquiries"""
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False, index=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    borrow_request_id = db.Column(db.Integer, db.ForeignKey('borrow_request.id'))
    
    # Message Content
    subject = db.Column(db.String(200))
    message = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='inquiry')  # inquiry, negotiation, confirmation, issue
    
    # Status
    is_read = db.Column(db.Boolean, default=False, index=True)
    date_sent = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    date_read = db.Column(db.DateTime)
    
    # Relationships
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_messages')
    
    def mark_as_read(self):
        self.is_read = True
        self.date_read = datetime.utcnow()
    
    def __repr__(self):
        return f'<ItemMessage {self.id}>'

class ItemReport(db.Model):
    """Professional Item Reporting System"""
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False, index=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    
    # Report Details
    reason = db.Column(db.String(50), nullable=False)  # inappropriate, fake, damaged, etc.
    description = db.Column(db.Text)
    evidence_images = db.Column(db.JSON)  # Store evidence image URLs
    
    # Status
    status = db.Column(db.String(20), default='pending')  # pending, investigating, resolved, dismissed
    admin_notes = db.Column(db.Text)
    
    # Timestamps
    date_reported = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    date_resolved = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<ItemReport {self.id}>'

class LostFoundItem(db.Model):
    """Enhanced Lost & Found system"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # Item Details
    category = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(50))
    brand = db.Column(db.String(100))
    distinctive_features = db.Column(db.Text)
    
    # Status
    status = db.Column(db.String(20), default='active')  # active, claimed, expired
    item_type = db.Column(db.String(10), nullable=False)  # lost, found
    
    # Location Information
    last_seen_location = db.Column(db.String(200))
    found_location = db.Column(db.String(200))
    detailed_location = db.Column(db.Text)
    
    # Contact Information
    reward_amount = db.Column(db.Float, default=0.0)
    contact_preference = db.Column(db.String(20), default='app')  # app, email, phone
    
    # Media
    images = db.Column(db.JSON)
    
    # Timestamps
    date_reported = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    date_lost_found = db.Column(db.Date)
    date_claimed = db.Column(db.DateTime)
    expiry_date = db.Column(db.DateTime)
    
    # Foreign Keys
    reporter_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    claimer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # Relationships
    matches_as_lost = db.relationship('ItemMatch', foreign_keys='ItemMatch.lost_item_id', backref='lost_item', lazy='dynamic')
    matches_as_found = db.relationship('ItemMatch', foreign_keys='ItemMatch.found_item_id', backref='found_item', lazy='dynamic')
    
    def __init__(self, **kwargs):
        super(LostFoundItem, self).__init__(**kwargs)
        # Set expiry date (30 days from now)
        self.expiry_date = datetime.utcnow() + timedelta(days=30)
    
    def mark_claimed(self, claimer_id):
        self.status = 'claimed'
        self.claimer_id = claimer_id
        self.date_claimed = datetime.utcnow()
    
    def is_expired(self):
        return datetime.utcnow() > self.expiry_date
    
    def calculate_match_score(self, other_item):
        """Calculate similarity score with another item"""
        score = 0
        if self.category.lower() == other_item.category.lower():
            score += 30
        if self.color and other_item.color and self.color.lower() == other_item.color.lower():
            score += 20
        if self.brand and other_item.brand and self.brand.lower() == other_item.brand.lower():
            score += 15
        # Add more sophisticated matching logic here
        return min(score, 100)
    
    def __repr__(self):
        return f'<LostFoundItem {self.title}>'

class Volunteer(db.Model):
    """Enhanced Volunteer management system"""
    id = db.Column(db.Integer, primary_key=True)
    
    # Volunteer Information
    motivation = db.Column(db.Text)
    experience = db.Column(db.Text)
    availability = db.Column(db.JSON)  # Store available days and times
    preferred_activities = db.Column(db.JSON)
    
    # Status
    status = db.Column(db.String(20), default='pending')  # pending, active, inactive, suspended
    join_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Performance Metrics
    total_hours = db.Column(db.Float, default=0.0)
    events_participated = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)
    
    # Recognition
    badges = db.Column(db.JSON)  # Store earned badges
    achievements = db.Column(db.JSON)
    
    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    skills = db.relationship('Skill', secondary=volunteer_skills, 
                           backref=db.backref('volunteers', lazy='dynamic'))
    event_participations = db.relationship('EventParticipation', backref='volunteer', lazy='dynamic')
    
    def add_hours(self, hours):
        self.total_hours += hours
        self.events_participated += 1
        self.check_achievements()
    
    def check_achievements(self):
        """Check and award achievements/badges"""
        if not self.badges:
            self.badges = []
        
        # Example achievements
        if self.total_hours >= 10 and 'Helper' not in self.badges:
            self.badges.append('Helper')
        if self.total_hours >= 50 and 'Dedicated Volunteer' not in self.badges:
            self.badges.append('Dedicated Volunteer')
        if self.total_hours >= 100 and 'Volunteer Champion' not in self.badges:
            self.badges.append('Volunteer Champion')
    
    def __repr__(self):
        return f'<Volunteer {self.user.username}>'

class Book(db.Model):
    """Enhanced Book marketplace"""
    id = db.Column(db.Integer, primary_key=True)
    
    # Book Information
    title = db.Column(db.String(200), nullable=False, index=True)
    author = db.Column(db.String(200), nullable=False)
    isbn = db.Column(db.String(20), index=True)
    edition = db.Column(db.String(50))
    publisher = db.Column(db.String(100))
    publication_year = db.Column(db.Integer)
    
    # Academic Information
    subject = db.Column(db.String(100), nullable=False, index=True)
    course = db.Column(db.String(100))
    semester = db.Column(db.String(20))
    
    # Condition and Pricing
    condition = db.Column(db.String(20), nullable=False)  # New, Like New, Good, Fair, Poor
    original_price = db.Column(db.Float)
    selling_price = db.Column(db.Float, nullable=False)
    is_negotiable = db.Column(db.Boolean, default=True)
    
    # Description and Features
    description = db.Column(db.Text)
    highlights = db.Column(db.Text)  # Important highlights/notes
    missing_pages = db.Column(db.Text)
    additional_materials = db.Column(db.Text)  # CDs, answer keys, etc.
    
    # Availability
    is_available = db.Column(db.Boolean, default=True)
    is_reserved = db.Column(db.Boolean, default=False)
    
    # Location and Delivery
    pickup_location = db.Column(db.String(200))
    delivery_available = db.Column(db.Boolean, default=False)
    delivery_charge = db.Column(db.Float, default=0.0)
    
    # Media
    images = db.Column(db.JSON)
    
    # Timestamps
    date_posted = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    date_sold = db.Column(db.DateTime)
    
    # Foreign Keys
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # Relationships
    purchase_requests = db.relationship('BookPurchaseRequest', backref='book', lazy='dynamic')
    
    def mark_sold(self, buyer_id):
        self.is_available = False
        self.buyer_id = buyer_id
        self.date_sold = datetime.utcnow()
    
    def calculate_depreciation(self):
        """Calculate book value depreciation"""
        if self.original_price and self.selling_price:
            return ((self.original_price - self.selling_price) / self.original_price) * 100
        return 0
    
    def __repr__(self):
        return f'<Book {self.title}>'

class Note(db.Model):
    """Enhanced Notes sharing platform with subject codes, units, and lab support"""
    id = db.Column(db.Integer, primary_key=True)
    
    # Note Information
    title = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text)
    content = db.Column(db.Text)  # For text notes
    
    # Enhanced Academic Information
    subject_code = db.Column(db.String(20), nullable=False, index=True)  # e.g., CS101, PHY201
    subject_name = db.Column(db.String(200), nullable=False, index=True)  # e.g., Introduction to Programming
    course = db.Column(db.String(100))
    semester = db.Column(db.String(20))
    academic_year = db.Column(db.String(10))
    professor = db.Column(db.String(100))
    
    # Unit and Lab Organization
    unit_number = db.Column(db.Integer, index=True)  # Unit 1, 2, 3, etc.
    unit_name = db.Column(db.String(200))  # e.g., "Introduction to Algorithms"
    chapter = db.Column(db.String(100))
    topic = db.Column(db.String(200))
    
    # Lab-specific fields
    is_lab_note = db.Column(db.Boolean, default=False, index=True)
    experiment_number = db.Column(db.Integer)  # Lab experiment number
    experiment_title = db.Column(db.String(200))  # Lab experiment title
    lab_session_date = db.Column(db.Date)
    
    # Note Type and Format
    note_type = db.Column(db.String(50))  # handwritten, typed, slides, summary, lab_report, etc.
    file_format = db.Column(db.String(20))  # pdf, docx, jpg, png
    file_path = db.Column(db.String(500))
    file_size = db.Column(db.Integer)  # in bytes
    page_count = db.Column(db.Integer)  # for PDFs
    
    # Enhanced PDF Support
    pdf_thumbnail = db.Column(db.String(500))  # Path to generated thumbnail
    pdf_preview_pages = db.Column(db.JSON)  # Store preview page URLs
    is_searchable_pdf = db.Column(db.Boolean, default=False)  # Text-based PDF vs scanned
    
    # Quality and Ratings
    rating = db.Column(db.Float, default=0.0)
    download_count = db.Column(db.Integer, default=0)
    view_count = db.Column(db.Integer, default=0)
    bookmark_count = db.Column(db.Integer, default=0)
    
    # Tags and Categories
    tags = db.Column(db.JSON)
    difficulty_level = db.Column(db.String(20))  # Beginner, Intermediate, Advanced
    note_quality = db.Column(db.String(20))  # Excellent, Good, Fair, Poor
    
    # Access Control and Sharing
    is_public = db.Column(db.Boolean, default=True)
    access_level = db.Column(db.String(20), default='free')  # free, premium, exchange
    sharing_permissions = db.Column(db.JSON)  # Custom sharing settings
    
    # Collaboration Features
    allows_annotations = db.Column(db.Boolean, default=True)
    allows_downloads = db.Column(db.Boolean, default=True)
    allows_comments = db.Column(db.Boolean, default=True)
    
    # Timestamps
    date_uploaded = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_accessed = db.Column(db.DateTime)
    
    # Foreign Keys
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    comments = db.relationship('NoteComment', backref='note', lazy='dynamic', 
                             cascade='all, delete-orphan')
    ratings = db.relationship('NoteRating', backref='note', lazy='dynamic',
                            cascade='all, delete-orphan')
    downloads = db.relationship('NoteDownload', backref='note', lazy='dynamic')
    bookmarks = db.relationship('NoteBookmark', backref='note', lazy='dynamic')
    annotations = db.relationship('NoteAnnotation', backref='note', lazy='dynamic')
    
    def increment_view(self):
        self.view_count += 1
        self.last_accessed = datetime.utcnow()
        db.session.commit()
    
    def increment_download(self, user_id):
        download = NoteDownload(note_id=self.id, user_id=user_id)
        db.session.add(download)
        self.download_count += 1
        db.session.commit()
    
    def get_average_rating(self):
        ratings = self.ratings.all()
        return sum(r.rating for r in ratings) / len(ratings) if ratings else 0.0
    
    def update_rating(self):
        self.rating = self.get_average_rating()
        db.session.commit()
    
    def get_file_size_display(self):
        """Convert file size to human readable format"""
        if not self.file_size:
            return "Unknown"
        
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def get_subject_display(self):
        """Get formatted subject display"""
        return f"{self.subject_code} - {self.subject_name}"
    
    def get_unit_display(self):
        """Get formatted unit display"""
        if self.unit_number and self.unit_name:
            return f"Unit {self.unit_number}: {self.unit_name}"
        elif self.unit_number:
            return f"Unit {self.unit_number}"
        return None
    
    def get_experiment_display(self):
        """Get formatted experiment display"""
        if self.experiment_number and self.experiment_title:
            return f"Experiment {self.experiment_number}: {self.experiment_title}"
        elif self.experiment_number:
            return f"Experiment {self.experiment_number}"
        return None
    
    @property
    def is_pdf(self):
        """Check if the note is a PDF file"""
        return self.file_format and self.file_format.lower() == 'pdf'
    
    def __repr__(self):
        return f'<Note {self.title}>'

# Additional models for enhanced functionality

class Rating(db.Model):
    """General rating system"""
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    rater_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rated_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    __table_args__ = (db.UniqueConstraint('rater_id', 'rated_id', name='unique_user_rating'),)

class ItemRating(db.Model):
    """Item-specific ratings"""
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    reviewer = db.relationship('User', foreign_keys=[user_id], 
                             backref=db.backref('item_ratings', lazy='dynamic'))
    item = db.relationship('Item', foreign_keys=[item_id], 
                          overlaps="rated_item,reviews")
    
    @property
    def review_text(self):
        """Alias for comment to maintain compatibility"""
        return self.comment
    
    __table_args__ = (db.UniqueConstraint('item_id', 'user_id', name='unique_item_rating'),)

class NoteRating(db.Model):
    """Note-specific ratings"""
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    note_id = db.Column(db.Integer, db.ForeignKey('note.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    __table_args__ = (db.UniqueConstraint('note_id', 'user_id', name='unique_note_rating'),)

class NoteComment(db.Model):
    """Comments on notes"""
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    note_id = db.Column(db.Integer, db.ForeignKey('note.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    user = db.relationship('User', backref='note_comments')

class NoteDownload(db.Model):
    """Track note downloads"""
    id = db.Column(db.Integer, primary_key=True)
    download_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    note_id = db.Column(db.Integer, db.ForeignKey('note.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class NoteBookmark(db.Model):
    """User bookmarks for notes"""
    id = db.Column(db.Integer, primary_key=True)
    bookmark_date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)  # Personal notes about the bookmark
    
    # Foreign Keys
    note_id = db.Column(db.Integer, db.ForeignKey('note.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    user = db.relationship('User', backref='bookmarked_notes')
    
    __table_args__ = (db.UniqueConstraint('note_id', 'user_id', name='unique_note_bookmark'),)

class NoteAnnotation(db.Model):
    """PDF annotations and highlights"""
    id = db.Column(db.Integer, primary_key=True)
    
    # Annotation Details
    annotation_type = db.Column(db.String(20), nullable=False)  # highlight, note, drawing
    content = db.Column(db.Text)  # Annotation text content
    color = db.Column(db.String(7), default='#ffff00')  # Hex color code
    
    # Position Information (for PDF coordinates)
    page_number = db.Column(db.Integer, nullable=False)
    x_coordinate = db.Column(db.Float)
    y_coordinate = db.Column(db.Float)
    width = db.Column(db.Float)
    height = db.Column(db.Float)
    
    # Additional metadata
    selected_text = db.Column(db.Text)  # Text that was highlighted
    is_public = db.Column(db.Boolean, default=False)  # Shared annotations
    
    # Timestamps
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    last_modified = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign Keys
    note_id = db.Column(db.Integer, db.ForeignKey('note.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    user = db.relationship('User', backref='note_annotations')
    
    def __repr__(self):
        return f'<NoteAnnotation {self.id}>'

class Subject(db.Model):
    """Subject master data for consistent subject codes and names"""
    id = db.Column(db.Integer, primary_key=True)
    subject_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    subject_name = db.Column(db.String(200), nullable=False)
    department = db.Column(db.String(100))
    semester = db.Column(db.Integer)
    credits = db.Column(db.Integer)
    description = db.Column(db.Text)
    
    # Lab information
    has_lab = db.Column(db.Boolean, default=False)
    lab_sessions = db.Column(db.Integer, default=0)  # Number of lab sessions
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    academic_year = db.Column(db.String(10))
    
    def __repr__(self):
        return f'<Subject {self.subject_code}>'

class Skill(db.Model):
    """Skills for volunteers"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50))
    description = db.Column(db.Text)

class Event(db.Model):
    """Volunteer events"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    date_time = db.Column(db.DateTime, nullable=False)
    duration_hours = db.Column(db.Float)
    location = db.Column(db.String(200))
    max_volunteers = db.Column(db.Integer)
    
    # Foreign Keys
    organizer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    organizer = db.relationship('User', backref='organized_events')
    participations = db.relationship('EventParticipation', backref='event', lazy='dynamic')

class EventParticipation(db.Model):
    """Track volunteer participation in events"""
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(20), default='registered')  # registered, attended, absent
    hours_contributed = db.Column(db.Float, default=0.0)
    feedback = db.Column(db.Text)
    
    # Foreign Keys
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('volunteer.id'), nullable=False)

class BookPurchaseRequest(db.Model):
    """Book purchase requests"""
    id = db.Column(db.Integer, primary_key=True)
    offered_price = db.Column(db.Float, nullable=False)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    buyer = db.relationship('User', backref='book_requests')

class ItemMatch(db.Model):
    """AI-powered matching for lost & found items"""
    id = db.Column(db.Integer, primary_key=True)
    match_score = db.Column(db.Float, nullable=False)
    match_details = db.Column(db.JSON)
    is_confirmed = db.Column(db.Boolean, default=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    lost_item_id = db.Column(db.Integer, db.ForeignKey('lost_found_item.id'), nullable=False)
    found_item_id = db.Column(db.Integer, db.ForeignKey('lost_found_item.id'), nullable=False)

class Notification(db.Model):
    """Real-time notification system"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    data = db.Column(db.JSON)  # Additional data for the notification
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    user = db.relationship('User', backref='notifications')

# User loader for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Event listeners for automatic operations
@event.listens_for(User, 'before_insert')
def generate_student_id(mapper, connection, target):
    """Generate unique student ID if not provided"""
    if not target.student_id:
        target.student_id = 'CC' + ''.join(secrets.choice(string.digits) for _ in range(6))

@event.listens_for(LostFoundItem, 'after_insert')
def check_for_matches(mapper, connection, target):
    """Automatically check for matches when new lost/found item is added"""
    # This would be implemented with a background task in production
    pass