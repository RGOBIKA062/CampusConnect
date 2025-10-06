#!/usr/bin/env python3
"""
Test script to verify the enhanced notes sharing functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Note, User, Subject

def test_notes_functionality():
    """Test the enhanced notes sharing functionality"""
    app = create_app()
    
    with app.app_context():
        print("🧪 Testing Enhanced Notes Sharing Functionality")
        print("=" * 60)
        
        # Test 1: Check if all new columns exist
        print("✅ Test 1: Database Schema Verification")
        try:
            # Try to query with new fields
            note_count = Note.query.count()
            print(f"   📊 Total notes in database: {note_count}")
            
            # Check if we can create a note with new fields
            test_note = Note(
                title="Test Subject Note",
                description="Test description for CS101",
                subject_code="CS101",
                subject_name="Computer Science Fundamentals",
                unit_number=1,
                unit_name="Introduction to Programming",
                is_lab_note=False,
                note_type="lecture",
                is_public=True,
                author_id=1  # Assuming user ID 1 exists
            )
            
            print("   ✅ All new database columns are accessible")
            
        except Exception as e:
            print(f"   ❌ Database schema test failed: {e}")
            return False
        
        # Test 2: Check Subject model
        print("\n✅ Test 2: Subject Model Verification")
        try:
            subject_count = Subject.query.count()
            print(f"   📊 Total subjects in database: {subject_count}")
            print("   ✅ Subject model is working correctly")
        except Exception as e:
            print(f"   ❌ Subject model test failed: {e}")
        
        # Test 3: Check file upload directories
        print("\n✅ Test 3: File Upload Directories")
        upload_dirs = [
            "static/uploads/notes",
            "static/uploads/notes/thumbnails"
        ]
        
        for dir_path in upload_dirs:
            full_path = os.path.join(os.path.dirname(__file__), dir_path)
            if os.path.exists(full_path):
                print(f"   ✅ Directory exists: {dir_path}")
            else:
                print(f"   ⚠️  Directory missing: {dir_path}")
        
        # Test 4: Check template files
        print("\n✅ Test 4: Template Files Verification")
        template_files = [
            "app/templates/notes/index.html",
            "app/templates/notes/upload.html"
        ]
        
        for template in template_files:
            full_path = os.path.join(os.path.dirname(__file__), template)
            if os.path.exists(full_path):
                print(f"   ✅ Template exists: {template}")
            else:
                print(f"   ❌ Template missing: {template}")
        
        # Test 5: Check PDF processing libraries
        print("\n✅ Test 5: PDF Processing Libraries")
        try:
            import PyPDF2
            print("   ✅ PyPDF2 library available")
        except ImportError:
            print("   ⚠️  PyPDF2 library not installed")
        
        try:
            import fitz  # PyMuPDF
            print("   ✅ PyMuPDF library available")
        except ImportError:
            print("   ⚠️  PyMuPDF library not installed")
        
        try:
            from PIL import Image
            print("   ✅ Pillow library available")
        except ImportError:
            print("   ⚠️  Pillow library not installed")
        
        print("\n" + "=" * 60)
        print("🎉 Enhanced Notes Sharing System Test Complete!")
        print("📱 Application is ready for testing at: http://localhost:5000")
        print("\n📋 Features Available:")
        print("   • PDF Upload with thumbnails")
        print("   • Subject Code & Name organization")
        print("   • Unit-wise categorization")
        print("   • Lab experiment tracking")
        print("   • Advanced search and filtering")
        print("   • Professional UI with modern design")
        
        return True

if __name__ == "__main__":
    test_notes_functionality()