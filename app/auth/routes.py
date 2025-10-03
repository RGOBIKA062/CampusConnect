import os
from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.utils import secure_filename
from werkzeug.urls import url_parse
from PIL import Image
from app import db
from app.auth import bp
from app.auth.forms import (LoginForm, RegistrationForm, EditProfileForm, 
                           ResetPasswordRequestForm, ResetPasswordForm, ChangePasswordForm)
from app.models import User
import secrets

def save_profile_picture(form_picture):
    """Save and resize profile picture"""
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'profiles', picture_fn)
    
    # Resize image
    output_size = (300, 300)
    img = Image.open(form_picture)
    img.thumbnail(output_size)
    img.save(picture_path)
    
    return picture_fn

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Enhanced login route with username/email support"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Support login with username or email
        user = User.query.filter(
            (User.username == form.username.data) | 
            (User.email == form.username.data)
        ).first()
        
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact support.', 'error')
                return redirect(url_for('auth.login'))
            
            login_user(user, remember=form.remember_me.data)
            user.last_seen = datetime.utcnow()
            db.session.commit()
            
            # Redirect to intended page or dashboard
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('main.dashboard')
            
            flash(f'Welcome back, {user.first_name}!', 'success')
            return redirect(next_page)
        else:
            flash('Invalid username/email or password', 'error')
    
    return render_template('auth/login.html', title='Sign In', form=form)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """Enhanced registration route"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            user = User(
                username=form.username.data,
                email=form.email.data.lower(),
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                phone=form.phone.data,
                student_id=form.student_id.data,
                course=form.course.data,
                year_of_study=form.year_of_study.data,
                department=form.department.data,
                is_hosteller=form.is_hosteller.data,
                hostel_name=form.hostel_name.data if form.is_hosteller.data else None,
                room_number=form.room_number.data if form.is_hosteller.data else None
            )
            user.set_password(form.password.data)
            
            db.session.add(user)
            db.session.commit()
            
            flash('Registration successful! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'error')
            current_app.logger.error(f'Registration error: {str(e)}')
    
    return render_template('auth/register.html', title='Register', form=form)

@bp.route('/logout')
@login_required
def logout():
    """Logout route"""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('main.index'))

@bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('auth/profile.html', title='My Profile', user=current_user)

@bp.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit profile route"""
    form = EditProfileForm(current_user.email)
    
    if form.validate_on_submit():
        try:
            # Handle profile picture upload
            if form.profile_image.data:
                picture_file = save_profile_picture(form.profile_image.data)
                current_user.profile_image = picture_file
            
            # Update user information
            current_user.first_name = form.first_name.data
            current_user.last_name = form.last_name.data
            current_user.email = form.email.data.lower()
            current_user.phone = form.phone.data
            current_user.bio = form.bio.data
            current_user.course = form.course.data
            current_user.year_of_study = form.year_of_study.data
            current_user.department = form.department.data
            current_user.is_hosteller = form.is_hosteller.data
            current_user.hostel_name = form.hostel_name.data if form.is_hosteller.data else None
            current_user.room_number = form.room_number.data if form.is_hosteller.data else None
            current_user.show_email = form.show_email.data
            current_user.show_phone = form.show_phone.data
            
            db.session.commit()
            flash('Your profile has been updated successfully!', 'success')
            return redirect(url_for('auth.profile'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating your profile.', 'error')
            current_app.logger.error(f'Profile update error: {str(e)}')
    
    elif request.method == 'GET':
        # Pre-populate form with current user data
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
        form.bio.data = current_user.bio
        form.course.data = current_user.course
        form.year_of_study.data = current_user.year_of_study
        form.department.data = current_user.department
        form.is_hosteller.data = current_user.is_hosteller
        form.hostel_name.data = current_user.hostel_name
        form.room_number.data = current_user.room_number
        form.show_email.data = current_user.show_email
        form.show_phone.data = current_user.show_phone
    
    return render_template('auth/edit_profile.html', title='Edit Profile', form=form)

@bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change password route"""
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        if current_user.check_password(form.current_password.data):
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash('Your password has been changed successfully!', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('Current password is incorrect.', 'error')
    
    return render_template('auth/change_password.html', title='Change Password', form=form)

@bp.route('/user/<username>')
def user_profile(username):
    """Public user profile page"""
    user = User.query.filter_by(username=username).first_or_404()
    
    # Get user's recent activities
    recent_items = user.items.filter_by(is_available=True).limit(5).all()
    recent_notes = user.notes.filter_by(is_public=True).limit(5).all()
    
    return render_template('auth/user_profile.html', 
                         title=f'{user.get_full_name()}\'s Profile', 
                         user=user,
                         recent_items=recent_items,
                         recent_notes=recent_notes)

@bp.route('/follow/<username>')
@login_required
def follow(username):
    """Follow a user"""
    user = User.query.filter_by(username=username).first()
    if user is None:
        flash('User not found.', 'error')
        return redirect(url_for('main.index'))
    if user == current_user:
        flash('You cannot follow yourself!', 'error')
        return redirect(url_for('auth.user_profile', username=username))
    
    current_user.follow(user)
    db.session.commit()
    flash(f'You are now following {user.get_full_name()}!', 'success')
    return redirect(url_for('auth.user_profile', username=username))

@bp.route('/unfollow/<username>')
@login_required
def unfollow(username):
    """Unfollow a user"""
    user = User.query.filter_by(username=username).first()
    if user is None:
        flash('User not found.', 'error')
        return redirect(url_for('main.index'))
    if user == current_user:
        flash('You cannot unfollow yourself!', 'error')
        return redirect(url_for('auth.user_profile', username=username))
    
    current_user.unfollow(user)
    db.session.commit()
    flash(f'You are no longer following {user.get_full_name()}.', 'info')
    return redirect(url_for('auth.user_profile', username=username))

# Import datetime at the top
from datetime import datetime