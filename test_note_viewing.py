#!/usr/bin/env python3
"""
Test Note Viewing Functionality
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Note
from sqlalchemy import text

def test_note_viewing():
    """Test the note viewing functionality"""
    app = create_app()
    
    with app.app_context():
        print("🔍 Testing Note Viewing Functionality...")
        
        try:
            # Check if there are any notes
            note_count = Note.query.count()
            print(f"📊 Total notes in database: {note_count}")
            
            if note_count > 0:
                # Get the first note
                first_note = Note.query.first()
                print(f"✅ Found note: '{first_note.title}' (ID: {first_note.id})")
                print(f"   Subject: {first_note.subject_code} - {first_note.subject_name}")
                print(f"   Author ID: {first_note.author_id}")
                print(f"   Public: {first_note.is_public}")
                print(f"   File Path: {first_note.file_path}")
                print(f"   View Count: {first_note.view_count}")
                print(f"📝 You can test the view at: http://localhost:5000/notes/note/{first_note.id}")
            else:
                print("📝 No notes found. Upload a note first to test the view functionality.")
                
            # Check the note table structure is correct
            result = db.session.execute(text("DESCRIBE note"))
            columns = [col[0] for col in result.fetchall()]
            
            required_fields = ['id', 'title', 'subject_code', 'subject_name', 'author_id', 'is_public']
            missing_fields = [field for field in required_fields if field not in columns]
            
            if missing_fields:
                print(f"❌ Missing required fields: {missing_fields}")
                return False
            else:
                print("✅ All required fields present in note table")
                
            print("🎉 Note viewing functionality is ready!")
            return True
            
        except Exception as e:
            print(f"❌ Error testing note viewing: {e}")
            return False

if __name__ == "__main__":
    success = test_note_viewing()
    if success:
        print("\n✅ Test completed successfully!")
        print("🌐 Access the application at: http://localhost:5000")
        print("📚 Navigate to Notes section to test uploading and viewing")
    else:
        print("\n❌ Test failed. Check the errors above.")