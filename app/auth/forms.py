from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, TextAreaField, SelectField, IntegerField, DateField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, Optional
from app.models import User

class LoginForm(FlaskForm):
    """Enhanced login form"""
    username = StringField('Username or Email', validators=[DataRequired(), Length(min=3, max=120)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')

class RegistrationForm(FlaskForm):
    """Comprehensive registration form"""
    # Basic Information
    username = StringField('Username', validators=[
        DataRequired(), 
        Length(min=3, max=20, message='Username must be between 3 and 20 characters')
    ])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=6, message='Password must be at least 6 characters')
    ])
    password2 = PasswordField('Confirm Password', validators=[
        DataRequired(), 
        EqualTo('password', message='Passwords must match')
    ])
    
    # Personal Information
    first_name = StringField('First Name', validators=[DataRequired(), Length(max=50)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(max=50)])
    phone = StringField('Phone Number', validators=[Optional(), Length(max=15)])
    
    # Academic Information
    student_id = StringField('Student ID', validators=[DataRequired(), Length(max=20)])
    course = StringField('Course/Program', validators=[DataRequired(), Length(max=100)])
    year_of_study = SelectField('Year of Study', choices=[
        (1, '1st Year'), (2, '2nd Year'), (3, '3rd Year'), 
        (4, '4th Year'), (5, '5th Year'), (6, '6th Year')
    ], coerce=int, validators=[DataRequired()])
    department = StringField('Department', validators=[DataRequired(), Length(max=100)])
    
    # Accommodation
    is_hosteller = BooleanField('I am a Hosteller')
    hostel_name = StringField('Hostel Name', validators=[Optional(), Length(max=100)])
    room_number = StringField('Room Number', validators=[Optional(), Length(max=20)])
    
    # Terms and Conditions
    accept_terms = BooleanField('I accept the Terms and Conditions', validators=[DataRequired()])
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email.')
    
    def validate_student_id(self, student_id):
        user = User.query.filter_by(student_id=student_id.data).first()
        if user:
            raise ValidationError('Student ID already registered.')

class EditProfileForm(FlaskForm):
    """Profile editing form"""
    first_name = StringField('First Name', validators=[DataRequired(), Length(max=50)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(max=50)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[Optional(), Length(max=15)])
    bio = TextAreaField('Bio', validators=[Optional(), Length(max=500)])
    
    # Academic Information
    course = StringField('Course/Program', validators=[DataRequired(), Length(max=100)])
    year_of_study = SelectField('Year of Study', choices=[
        (1, '1st Year'), (2, '2nd Year'), (3, '3rd Year'), 
        (4, '4th Year'), (5, '5th Year'), (6, '6th Year')
    ], coerce=int, validators=[DataRequired()])
    department = StringField('Department', validators=[DataRequired(), Length(max=100)])
    
    # Accommodation
    is_hosteller = BooleanField('I am a Hosteller')
    hostel_name = StringField('Hostel Name', validators=[Optional(), Length(max=100)])
    room_number = StringField('Room Number', validators=[Optional(), Length(max=20)])
    
    # Privacy Settings
    show_email = BooleanField('Show email in profile')
    show_phone = BooleanField('Show phone in profile')
    
    # Profile Picture
    profile_image = FileField('Profile Picture', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])
    
    def __init__(self, original_email, *args, **kwargs):
        super(EditProfileForm, self).__init__(*args, **kwargs)
        self.original_email = original_email
    
    def validate_email(self, email):
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Email already registered. Please use a different email.')

class ResetPasswordRequestForm(FlaskForm):
    """Password reset request form"""
    email = StringField('Email', validators=[DataRequired(), Email()])

class ResetPasswordForm(FlaskForm):
    """Password reset form"""
    password = PasswordField('New Password', validators=[
        DataRequired(), 
        Length(min=6, message='Password must be at least 6 characters')
    ])
    password2 = PasswordField('Confirm New Password', validators=[
        DataRequired(), 
        EqualTo('password', message='Passwords must match')
    ])

class ChangePasswordForm(FlaskForm):
    """Change password form for logged-in users"""
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[
        DataRequired(), 
        Length(min=6, message='Password must be at least 6 characters')
    ])
    new_password2 = PasswordField('Confirm New Password', validators=[
        DataRequired(), 
        EqualTo('new_password', message='Passwords must match')
    ])