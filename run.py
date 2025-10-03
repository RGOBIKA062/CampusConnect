from app import create_app, db
from app.models import User, Item, LostFoundItem, Volunteer, Book, Note

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db, 
        'User': User, 
        'Item': Item, 
        'LostFoundItem': LostFoundItem,
        'Volunteer': Volunteer, 
        'Book': Book, 
        'Note': Note
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)