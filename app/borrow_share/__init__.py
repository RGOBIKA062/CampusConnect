from flask import Blueprint

bp = Blueprint('borrow_share', __name__)

from app.borrow_share import routes