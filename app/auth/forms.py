from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField, IntegerField
from wtforms.validators import DataRequired, ValidationError, Email, EqualTo, Length, Regexp, NumberRange
from app.models import User


class LoginForm(FlaskForm):
    """User login form"""
    username = StringField('Username', validators=[DataRequired()], 
                          render_kw={"placeholder": "Enter your username"})
    password = PasswordField('Password', validators=[DataRequired()],
                           render_kw={"placeholder": "Enter your password"})
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """User registration form with comprehensive validation"""
    
    # Basic Information
    username = StringField('Username', validators=[
        DataRequired(), 
        Length(min=3, max=20),
        Regexp('^[A-Za-z][A-Za-z0-9_.]*$', message='Username must start with a letter and contain only letters, numbers, dots, or underscores.')
    ], render_kw={"placeholder": "Choose a unique username"})
    
    email = StringField('Email', validators=[
        DataRequired(), 
        Email(),
        Length(max=120)
    ], render_kw={"placeholder": "your.email@university.edu"})
    
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long.')
    ], render_kw={"placeholder": "Create a strong password"})
    
    password2 = PasswordField('Repeat Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ], render_kw={"placeholder": "Confirm your password"})
    
    # Personal Information
    first_name = StringField('First Name', validators=[
        DataRequired(),
        Length(min=2, max=50),
        Regexp('^[A-Za-z ]+$', message='First name must contain only letters and spaces.')
    ], render_kw={"placeholder": "Your first name"})
    
    last_name = StringField('Last Name', validators=[
        DataRequired(),
        Length(min=2, max=50),
        Regexp('^[A-Za-z ]+$', message='Last name must contain only letters and spaces.')
    ], render_kw={"placeholder": "Your last name"})
    
    phone = StringField('Phone Number', validators=[
        Length(min=10, max=15),
        Regexp(r'^[0-9+\-\s()]+$', message='Please enter a valid phone number.')
    ], render_kw={"placeholder": "Your phone number"})
    
    # Academic Information
    student_id = StringField('Student ID', validators=[
        DataRequired(),
        Length(min=5, max=20),
        Regexp('^[A-Z0-9]+$', message='Student ID must contain only uppercase letters and numbers.')
    ], render_kw={"placeholder": "Your student ID"})
    
    course = StringField('Course/Program', validators=[
        DataRequired(),
        Length(min=2, max=100)
    ], render_kw={"placeholder": "e.g., Computer Science, Engineering"})
    
    year_of_study = SelectField('Year of Study', choices=[
        (1, '1st Year'),
        (2, '2nd Year'),
        (3, '3rd Year'),
        (4, '4th Year'),
        (5, '5th Year'),
        (6, '6th Year')
    ], coerce=int, validators=[DataRequired()])
    
    department = StringField('Department', validators=[
        DataRequired(),
        Length(min=2, max=100)
    ], render_kw={"placeholder": "e.g., Computer Science, Mechanical Engineering"})
    
    # Housing Information
    is_hosteller = BooleanField('I am a Hosteller (Living in campus housing)')
    
    hostel_name = StringField('Hostel Name', validators=[
        Length(max=100)
    ], render_kw={"placeholder": "Enter your hostel name"})
    
    room_number = StringField('Room Number', validators=[
        Length(max=20)
    ], render_kw={"placeholder": "Enter your room number"})
    
    # Terms and Privacy
    accept_terms = BooleanField('I accept the Terms of Service and Privacy Policy', validators=[
        DataRequired(message='You must accept the terms and conditions to register.')
    ])
    
    submit = SubmitField('Create Account')
    
    def validate_username(self, username):
        """Check if username is already taken"""
        user = User.query.filter_by(username=username.data.lower()).first()
        if user:
            raise ValidationError('Username is already taken. Please choose a different one.')
    
    def validate_email(self, email):
        """Check if email is already registered"""
        user = User.query.filter_by(email=email.data.lower()).first()
        if user:
            raise ValidationError('Email is already registered. Please use a different email address.')
    
    def validate_student_id(self, student_id):
        """Check if student ID is already registered"""
        user = User.query.filter_by(student_id=student_id.data.upper()).first()
        if user:
            raise ValidationError('Student ID is already registered. Please contact support if this is an error.')


class EditProfileForm(FlaskForm):
    """Edit user profile form"""
    first_name = StringField('First Name', validators=[
        DataRequired(),
        Length(min=2, max=50)
    ])
    
    last_name = StringField('Last Name', validators=[
        DataRequired(),
        Length(min=2, max=50)
    ])
    
    email = StringField('Email', validators=[
        DataRequired(),
        Email(),
        Length(max=120)
    ])
    
    phone = StringField('Phone Number', validators=[
        Length(min=10, max=15)
    ])
    
    course = StringField('Course/Program', validators=[
        DataRequired(),
        Length(min=2, max=100)
    ])
    
    year_of_study = SelectField('Year of Study', choices=[
        (1, '1st Year'),
        (2, '2nd Year'),
        (3, '3rd Year'),
        (4, '4th Year'),
        (5, '5th Year'),
        (6, '6th Year')
    ], coerce=int)
    
    department = StringField('Department', validators=[
        DataRequired(),
        Length(min=2, max=100)
    ])
    
    is_hosteller = BooleanField('I am a Hosteller')
    
    hostel_name = StringField('Hostel Name', validators=[
        Length(max=100)
    ])
    
    room_number = StringField('Room Number', validators=[
        Length(max=20)
    ])
    
    # Privacy Settings
    show_email = BooleanField('Show email on public profile')
    show_phone = BooleanField('Show phone on public profile')
    
    bio = TextAreaField('Bio', validators=[Length(max=300)],
                       render_kw={"placeholder": "Tell us about yourself..."})
    
    picture = FileField('Update Profile Picture', validators=[
        FileAllowed(['jpg', 'png', 'jpeg'], 'Images only!')
    ])
    
    submit = SubmitField('Update Profile')
    
    def __init__(self, original_email, *args, **kwargs):
        super(EditProfileForm, self).__init__(*args, **kwargs)
        self.original_email = original_email
    
    def validate_email(self, email):
        """Check if email is already taken by another user"""
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data.lower()).first()
            if user:
                raise ValidationError('Email is already registered. Please use a different email address.')


class ResetPasswordRequestForm(FlaskForm):
    """Password reset request form"""
    email = StringField('Email', validators=[
        DataRequired(),
        Email()
    ], render_kw={"placeholder": "Enter your registered email"})
    
    submit = SubmitField('Request Password Reset')


class ResetPasswordForm(FlaskForm):
    """Password reset form"""
    password = PasswordField('New Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    
    password2 = PasswordField('Repeat Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    
    submit = SubmitField('Reset Password')


class ChangePasswordForm(FlaskForm):
    """Change password form for logged-in users"""
    current_password = PasswordField('Current Password', validators=[
        DataRequired()
    ])
    
    new_password = PasswordField('New Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    
    new_password2 = PasswordField('Repeat New Password', validators=[
        DataRequired(),
        EqualTo('new_password', message='Passwords must match.')
    ])
    
    submit = SubmitField('Change Password')