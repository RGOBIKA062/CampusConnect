from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.lost_found import bp

@bp.route('/')
@bp.route('/index')
def index():
    """Lost & Found main page"""
    return render_template('lost_found/index.html', title='Lost & Found')

@bp.route('/report')
@login_required
def report_item():
    """Report lost or found item"""
    return render_template('lost_found/report.html', title='Report Item')