from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.volunteer import bp

@bp.route('/')
@bp.route('/index')
def index():
    """Volunteer main page"""
    return render_template('volunteer/index.html', title='Volunteer Hub')

@bp.route('/register')
@login_required
def register():
    """Register as volunteer"""
    return render_template('volunteer/register.html', title='Volunteer Registration')