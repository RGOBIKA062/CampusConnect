from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.notes import bp

@bp.route('/')
@bp.route('/index')
def index():
    """Notes sharing main page"""
    return render_template('notes/index.html', title='Notes Sharing')

@bp.route('/upload')
@login_required
def upload_note():
    """Upload a note"""
    return render_template('notes/upload.html', title='Upload Note')