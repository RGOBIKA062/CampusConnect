"""
Professional Form System for Borrow & Share
Advanced form handling with comprehensive validation
By: Senior Software Developer with 25+ Years Experience
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import (StringField, TextAreaField, SelectField, IntegerField, 
                    FloatField, BooleanField, DateField, SubmitField, 
                    MultipleFileField, HiddenField, DateTimeField)
from wtforms.validators import (DataRequired, Length, NumberRange, Optional, 
                              ValidationError, Email, URL)
from wtforms.widgets import TextArea, Select
from datetime import datetime, date, timedelta
from app.models import Item, ItemCategory
import re

class ProfessionalTextArea(TextArea):
    """Enhanced TextArea widget with character counting"""
    def __call__(self, field, **kwargs):
        kwargs.setdefault('class', 'form-control')
        kwargs.setdefault('rows', 4)
        return super().__call__(field, **kwargs)

class ItemAddForm(FlaskForm):
    """Professional Item Addition Form with Comprehensive Validation"""
    
    # Basic Information
    title = StringField(
        'Item Title',
        validators=[
            DataRequired(message="Title is required"),
            Length(min=3, max=200, message="Title must be between 3 and 200 characters")
        ],
        render_kw={
            "placeholder": "e.g., Scientific Calculator, Guitar, Textbook",
            "class": "form-control"
        }
    )
    
    description = TextAreaField(
        'Detailed Description',
        validators=[
            DataRequired(message="Description is required"),
            Length(min=20, max=2000, message="Description must be between 20 and 2000 characters")
        ],
        widget=ProfessionalTextArea(),
        render_kw={
            "placeholder": "Provide detailed information about your item, its condition, what's included, and any special instructions...",
            "class": "form-control",
            "rows": 6
        }
    )
    
    # Categorization
    category = SelectField(
        'Category',
        validators=[DataRequired(message="Please select a category")],
        choices=[],
        render_kw={"class": "form-select"}
    )
    
    subcategory = StringField(
        'Subcategory (Optional)',
        validators=[Optional(), Length(max=50)],
        render_kw={
            "placeholder": "e.g., Textbooks, Musical Instruments",
            "class": "form-control"
        }
    )
    
    tags = StringField(
        'Tags (comma-separated)',
        validators=[Optional(), Length(max=200)],
        render_kw={
            "placeholder": "e.g., electronics, portable, battery-powered",
            "class": "form-control"
        }
    )
    
    # Item Details
    condition = SelectField(
        'Condition',
        validators=[DataRequired()],
        choices=[
            ('excellent', '🌟 Excellent - Like new'),
            ('good', '👍 Good - Minor wear'),
            ('fair', '👌 Fair - Some wear but functional'),
            ('poor', '⚠️ Poor - Significant wear')
        ],
        default='good',
        render_kw={"class": "form-select"}
    )
    
    brand = StringField(
        'Brand',
        validators=[Optional(), Length(max=100)],
        render_kw={
            "placeholder": "e.g., Apple, Samsung, Canon",
            "class": "form-control"
        }
    )
    
    model = StringField(
        'Model',
        validators=[Optional(), Length(max=100)],
        render_kw={
            "placeholder": "e.g., iPhone 13, MacBook Pro",
            "class": "form-control"
        }
    )
    
    serial_number = StringField(
        'Serial Number (Optional)',
        validators=[Optional(), Length(max=100)],
        render_kw={
            "placeholder": "For valuable items",
            "class": "form-control"
        }
    )
    
    # Financial Information
    estimated_value = FloatField(
        'Estimated Value ($)',
        validators=[
            Optional(),
            NumberRange(min=0, max=50000, message="Value must be between $0 and $50,000")
        ],
        render_kw={
            "placeholder": "Current market value",
            "class": "form-control",
            "step": "0.01"
        }
    )
    
    original_price = FloatField(
        'Original Purchase Price ($)',
        validators=[
            Optional(),
            NumberRange(min=0, max=50000, message="Price must be between $0 and $50,000")
        ],
        render_kw={
            "placeholder": "What you paid for it",
            "class": "form-control",
            "step": "0.01"
        }
    )
    
    deposit_amount = FloatField(
        'Security Deposit ($)',
        validators=[
            Optional(),
            NumberRange(min=0, max=1000, message="Deposit must be between $0 and $1,000")
        ],
        default=0.0,
        render_kw={
            "placeholder": "0.00",
            "class": "form-control",
            "step": "0.01"
        }
    )
    
    replacement_cost = FloatField(
        'Replacement Cost ($)',
        validators=[
            Optional(),
            NumberRange(min=0, max=50000, message="Cost must be between $0 and $50,000")
        ],
        render_kw={
            "placeholder": "Cost to replace if damaged/lost",
            "class": "form-control",
            "step": "0.01"
        }
    )
    
    # Availability Rules
    max_borrow_days = IntegerField(
        'Maximum Borrow Days',
        validators=[
            DataRequired(message="Please specify maximum borrow days"),
            NumberRange(min=1, max=365, message="Must be between 1 and 365 days")
        ],
        default=7,
        render_kw={"class": "form-control", "min": "1", "max": "365"}
    )
    
    min_borrow_days = IntegerField(
        'Minimum Borrow Days',
        validators=[
            Optional(),
            NumberRange(min=1, max=30, message="Must be between 1 and 30 days")
        ],
        default=1,
        render_kw={"class": "form-control", "min": "1", "max": "30"}
    )
    
    # Location Information
    pickup_location = StringField(
        'Pickup Location',
        validators=[
            DataRequired(message="Pickup location is required"),
            Length(min=5, max=200, message="Location must be between 5 and 200 characters")
        ],
        render_kw={
            "placeholder": "e.g., Main Library, Engineering Building, My Dorm",
            "class": "form-control"
        }
    )
    
    # Delivery Options
    is_delivery_available = BooleanField(
        'Delivery Available',
        default=False,
        render_kw={"class": "form-check-input"}
    )
    
    delivery_radius = FloatField(
        'Delivery Radius (km)',
        validators=[
            Optional(),
            NumberRange(min=0, max=50, message="Radius must be between 0 and 50 km")
        ],
        default=0.0,
        render_kw={
            "placeholder": "0.0",
            "class": "form-control",
            "step": "0.1"
        }
    )
    
    delivery_fee = FloatField(
        'Delivery Fee ($)',
        validators=[
            Optional(),
            NumberRange(min=0, max=100, message="Fee must be between $0 and $100")
        ],
        default=0.0,
        render_kw={
            "placeholder": "0.00",
            "class": "form-control",
            "step": "0.01"
        }
    )
    
    # Additional Information
    accessories_included = TextAreaField(
        'Accessories Included',
        validators=[Optional(), Length(max=500)],
        render_kw={
            "placeholder": "List any accessories, cables, manuals, etc. that come with the item",
            "class": "form-control",
            "rows": 3
        }
    )
    
    specifications = TextAreaField(
        'Technical Specifications',
        validators=[Optional(), Length(max=1000)],
        render_kw={
            "placeholder": "Technical details, dimensions, compatibility, etc.",
            "class": "form-control",
            "rows": 4
        }
    )
    
    # Images
    primary_image = FileField(
        'Primary Image',
        validators=[
            FileRequired(message="At least one image is required"),
            FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 
                       message="Only image files are allowed (JPG, PNG, GIF, WebP)")
        ],
        render_kw={"class": "form-control", "accept": "image/*"}
    )
    
    additional_images = MultipleFileField(
        'Additional Images (Optional)',
        validators=[
            Optional(),
            FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 
                       message="Only image files are allowed")
        ],
        render_kw={
            "class": "form-control", 
            "accept": "image/*",
            "multiple": True
        }
    )
    
    # Image captions
    image_captions = TextAreaField(
        'Image Captions (one per line)',
        validators=[Optional(), Length(max=500)],
        render_kw={
            "placeholder": "Caption for image 1\\nCaption for image 2\\nCaption for image 3",
            "class": "form-control",
            "rows": 3
        }
    )
    
    # Special Features
    featured = BooleanField(
        'Feature this item (if eligible)',
        default=False,
        render_kw={"class": "form-check-input"}
    )
    
    submit = SubmitField(
        'Add Item',
        render_kw={"class": "btn btn-primary btn-lg"}
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.populate_categories()
    
    def populate_categories(self):
        """Populate category choices dynamically"""
        categories = [
            ('electronics', '📱 Electronics'),
            ('books_study', '📚 Books & Study Materials'),
            ('sports_fitness', '🏃 Sports & Fitness'),
            ('musical_instruments', '🎵 Musical Instruments'),
            ('tools_equipment', '🔧 Tools & Equipment'),
            ('clothing_accessories', '👕 Clothing & Accessories'),
            ('home_living', '🏠 Home & Living'),
            ('transportation', '🚲 Transportation'),
            ('art_craft', '🎨 Art & Craft Supplies'),
            ('games_entertainment', '🎮 Games & Entertainment'),
            ('laboratory_equipment', '🔬 Laboratory Equipment'),
            ('textbooks', '📖 Textbooks'),
            ('other', '📦 Other')
        ]
        self.category.choices = [('', 'Select a category...')] + categories
    
    def validate_min_borrow_days(self, field):
        """Ensure min_borrow_days <= max_borrow_days"""
        if field.data and self.max_borrow_days.data:
            if field.data > self.max_borrow_days.data:
                raise ValidationError('Minimum days cannot be greater than maximum days.')
    
    def validate_delivery_radius(self, field):
        """Validate delivery radius when delivery is available"""
        if self.is_delivery_available.data and (not field.data or field.data <= 0):
            raise ValidationError('Delivery radius must be greater than 0 when delivery is available.')
    
    def validate_tags(self, field):
        """Validate and clean tags"""
        if field.data:
            tags = [tag.strip().lower() for tag in field.data.split(',')]
            tags = [tag for tag in tags if tag and len(tag) >= 2]
            if len(tags) > 10:
                raise ValidationError('Maximum 10 tags allowed.')
            field.data = ', '.join(tags)

class BorrowRequestForm(FlaskForm):
    """Professional Borrow Request Form"""
    
    requested_days = IntegerField(
        'Days Needed',
        validators=[
            DataRequired(message="Please specify how many days you need the item"),
            NumberRange(min=1, max=365, message="Must be between 1 and 365 days")
        ],
        render_kw={"class": "form-control", "min": "1"}
    )
    
    message = TextAreaField(
        'Message to Owner',
        validators=[
            DataRequired(message="Please explain why you need this item"),
            Length(min=10, max=500, message="Message must be between 10 and 500 characters")
        ],
        render_kw={
            "placeholder": "Explain why you need this item, how you'll take care of it, and any relevant details...",
            "class": "form-control",
            "rows": 4
        }
    )
    
    purpose = StringField(
        'Purpose/Use Case',
        validators=[
            DataRequired(message="Please specify the purpose"),
            Length(min=5, max=200, message="Purpose must be between 5 and 200 characters")
        ],
        render_kw={
            "placeholder": "e.g., School project, presentation, event",
            "class": "form-control"
        }
    )
    
    urgency_level = SelectField(
        'Urgency Level',
        validators=[DataRequired()],
        choices=[
            ('low', '🟢 Low - Flexible timing'),
            ('normal', '🟡 Normal - Standard request'),
            ('high', '🟠 High - Needed soon'),
            ('urgent', '🔴 Urgent - Needed ASAP')
        ],
        default='normal',
        render_kw={"class": "form-select"}
    )
    
    preferred_pickup_date = DateTimeField(
        'Preferred Pickup Date & Time',
        validators=[Optional()],
        format='%Y-%m-%dT%H:%M',
        render_kw={
            "class": "form-control",
            "type": "datetime-local"
        }
    )
    
    pickup_method = SelectField(
        'Pickup Method',
        validators=[DataRequired()],
        choices=[
            ('pickup', '📍 I will pick up from specified location'),
            ('delivery', '🚚 Request delivery (if available)'),
            ('meetup', '🤝 Arrange meetup location')
        ],
        default='pickup',
        render_kw={"class": "form-select"}
    )
    
    meetup_location = StringField(
        'Preferred Meetup Location',
        validators=[Optional(), Length(max=200)],
        render_kw={
            "placeholder": "Only if you selected meetup option",
            "class": "form-control"
        }
    )
    
    special_instructions = TextAreaField(
        'Special Instructions',
        validators=[Optional(), Length(max=300)],
        render_kw={
            "placeholder": "Any special handling instructions or requests...",
            "class": "form-control",
            "rows": 3
        }
    )
    
    agreement_accepted = BooleanField(
        'I agree to the borrowing terms and conditions',
        validators=[DataRequired(message="You must accept the terms and conditions")],
        render_kw={"class": "form-check-input"}
    )
    
    submit = SubmitField(
        'Send Borrow Request',
        render_kw={"class": "btn btn-success btn-lg"}
    )
    
    def validate_preferred_pickup_date(self, field):
        """Ensure pickup date is in the future"""
        if field.data and field.data <= datetime.now():
            raise ValidationError('Pickup date must be in the future.')
    
    def validate_meetup_location(self, field):
        """Validate meetup location when meetup is selected"""
        if self.pickup_method.data == 'meetup' and not field.data:
            raise ValidationError('Meetup location is required when selecting meetup option.')

class ItemSearchForm(FlaskForm):
    """Professional Search Form with Advanced Filters"""
    
    search_query = StringField(
        'Search',
        validators=[Optional(), Length(max=200)],
        render_kw={
            "placeholder": "Search for items, brands, or keywords...",
            "class": "form-control form-control-lg"
        }
    )
    
    category = SelectField(
        'Category',
        validators=[Optional()],
        choices=[],
        render_kw={"class": "form-select"}
    )
    
    condition = SelectField(
        'Condition',
        validators=[Optional()],
        choices=[
            ('', 'Any Condition'),
            ('excellent', 'Excellent'),
            ('good', 'Good'),
            ('fair', 'Fair'),
            ('poor', 'Poor')
        ],
        render_kw={"class": "form-select"}
    )
    
    location = StringField(
        'Location',
        validators=[Optional(), Length(max=100)],
        render_kw={
            "placeholder": "Campus area or building",
            "class": "form-control"
        }
    )
    
    max_days = IntegerField(
        'Max Borrow Days',
        validators=[Optional(), NumberRange(min=1, max=365)],
        render_kw={"class": "form-control", "min": "1"}
    )
    
    delivery_available = BooleanField(
        'Delivery Available',
        render_kw={"class": "form-check-input"}
    )
    
    sort_by = SelectField(
        'Sort By',
        choices=[
            ('newest', 'Newest First'),
            ('oldest', 'Oldest First'),
            ('popular', 'Most Popular'),
            ('rating', 'Highest Rated'),
            ('distance', 'Nearest First'),
            ('price_low', 'Lowest Deposit'),
            ('price_high', 'Highest Value')
        ],
        default='newest',
        render_kw={"class": "form-select"}
    )
    
    submit = SubmitField(
        'Search',
        render_kw={"class": "btn btn-primary"}
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.populate_categories()
    
    def populate_categories(self):
        """Populate category choices"""
        categories = [
            ('electronics', 'Electronics'),
            ('books_study', 'Books & Study'),
            ('sports_fitness', 'Sports & Fitness'),
            ('musical_instruments', 'Musical Instruments'),
            ('tools_equipment', 'Tools & Equipment'),
            ('clothing_accessories', 'Clothing & Accessories'),
            ('home_living', 'Home & Living'),
            ('transportation', 'Transportation'),
            ('art_craft', 'Art & Craft'),
            ('games_entertainment', 'Games & Entertainment'),
            ('other', 'Other')
        ]
        self.category.choices = [('', 'All Categories')] + categories