#!/usr/bin/env python3
"""
Simple test to check PDF upload functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.utils.pdf_manager import pdf_manager

def test_pdf_upload():
    """Test PDF upload functionality"""
    print("🧪 Testing PDF Upload Functionality")
    print("=" * 50)
    
    app = create_app()
    
    with app.app_context():
        # Test 1: Check upload directories
        print("✅ Test 1: Upload Directories")
        pdf_manager.ensure_upload_directory()
        
        upload_dirs = [
            'static/uploads/notes',
            'static/uploads/notes/pdfs',
            'static/uploads/notes/thumbnails',
            'static/uploads/notes/previews',
            'static/uploads/notes/temp'
        ]
        
        for dir_path in upload_dirs:
            full_path = os.path.join(app.root_path, dir_path)
            if os.path.exists(full_path):
                print(f"   ✅ Directory exists: {dir_path}")
            else:
                print(f"   ❌ Directory missing: {dir_path}")
                try:
                    os.makedirs(full_path, exist_ok=True)
                    print(f"   ✅ Created directory: {dir_path}")
                except Exception as e:
                    print(f"   ❌ Failed to create directory: {e}")
        
        # Test 2: Check PDF libraries
        print("\n✅ Test 2: PDF Processing Libraries")
        try:
            import PyPDF2
            print("   ✅ PyPDF2 available")
        except ImportError as e:
            print(f"   ❌ PyPDF2 not available: {e}")
        
        try:
            import fitz
            print("   ✅ PyMuPDF available")
        except ImportError as e:
            print(f"   ❌ PyMuPDF not available: {e}")
        
        try:
            from PIL import Image
            print("   ✅ Pillow available")
        except ImportError as e:
            print(f"   ❌ Pillow not available: {e}")
        
        # Test 3: File validation
        print("\n✅ Test 3: File Validation")
        
        # Test allowed file check
        test_files = [
            "test.pdf",
            "test.txt",
            "document.PDF",
            "",
            None
        ]
        
        for test_file in test_files:
            result = pdf_manager.allowed_file(test_file) if test_file else False
            status = "✅" if (test_file and test_file.lower().endswith('.pdf')) == result else "❌"
            print(f"   {status} File: {test_file} -> Allowed: {result}")
        
        print("\n" + "=" * 50)
        print("🎉 PDF Upload Test Complete!")
        print("📋 Summary:")
        print("   • Upload directories verified/created")
        print("   • PDF processing libraries checked")
        print("   • File validation tested")
        print("\n💡 If upload still fails, check:")
        print("   • File permissions in upload directories")
        print("   • Flask form validation")
        print("   • Database connectivity")
        print("   • Browser developer console for JS errors")

if __name__ == "__main__":
    test_pdf_upload()