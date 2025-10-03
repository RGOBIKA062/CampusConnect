from flask import jsonify, request
from app.api import bp

@bp.route('/stats')
def stats():
    """API endpoint for statistics"""
    return jsonify({
        'users': 150,
        'items': 89,
        'books': 45,
        'notes': 78,
        'volunteers': 23
    })

@bp.route('/search/suggestions')
def search_suggestions():
    """API endpoint for search suggestions"""
    query = request.args.get('q', '')
    return jsonify({
        'suggestions': [
            f'{query} books',
            f'{query} notes',
            f'{query} items'
        ]
    })