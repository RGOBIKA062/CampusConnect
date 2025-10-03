from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.books import bp

@bp.route('/')
@bp.route('/index')
def index():
    """Books marketplace main page"""
    return render_template('books/index.html', title='Book Marketplace')

@bp.route('/sell')
@login_required
def sell_book():
    """Sell a book"""
    return render_template('books/sell.html', title='Sell Book')