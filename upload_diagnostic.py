#!/usr/bin/env python3
"""
Comprehensive Upload Diagnostic Tool
Senior Developer Level Debugging (25+ years experience approach)
"""

import sys
import os
import tempfile
import logging
from io import BytesIO

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Note, User
from app.notes.forms import NoteUploadForm
from app.utils.pdf_manager import pdf_manager
from flask_login import login_user

def create_test_pdf():
    """Create a minimal test PDF for upload testing"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        p.drawString(100, 750, "Test PDF for Upload")
        p.drawString(100, 700, "This is a test document for debugging.")
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return buffer
    except ImportError:
        # Fallback: create minimal PDF manually
        # This is a very basic PDF structure
        pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj

2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj

3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
>>
endobj

4 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
100 700 Td
(Test PDF) Tj
ET
endstream
endobj

xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000199 00000 n 
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
293
%%EOF"""
        buffer = BytesIO(pdf_content)
        return buffer

class MockFile:
    """Mock file object for testing"""
    def __init__(self, content, filename):
        self.content = content
        self.filename = filename
        self.content.seek(0)
    
    def save(self, path):
        with open(path, 'wb') as f:
            self.content.seek(0)
            f.write(self.content.read())
    
    def seek(self, pos, whence=0):
        return self.content.seek(pos, whence)
    
    def tell(self):
        return self.content.tell()
    
    def read(self, size=-1):
        return self.content.read(size)

def comprehensive_upload_test():
    """Comprehensive test of the upload pipeline"""
    print("🔧 SENIOR DEVELOPER DIAGNOSTIC: Upload Pipeline Analysis")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        # Setup logging for detailed debugging
        logging.basicConfig(level=logging.DEBUG)
        logger = logging.getLogger(__name__)
        
        print("📋 Phase 1: Infrastructure Validation")
        print("-" * 40)
        
        # Test 1: Database Connection
        try:
            db.session.execute('SELECT 1').fetchone()
            print("   ✅ Database connection: WORKING")
        except Exception as e:
            print(f"   ❌ Database connection: FAILED - {e}")
            return False
        
        # Test 2: Upload Directories
        try:
            pdf_manager.ensure_upload_directory()
            print("   ✅ Upload directories: CREATED/VERIFIED")
        except Exception as e:
            print(f"   ❌ Upload directories: FAILED - {e}")
            return False
        
        # Test 3: File Permissions
        try:
            test_path = os.path.join(app.root_path, 'static/uploads/notes/pdfs')
            test_file = os.path.join(test_path, 'permission_test.txt')
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            print("   ✅ File permissions: WORKING")
        except Exception as e:
            print(f"   ❌ File permissions: FAILED - {e}")
            return False
        
        print("\\n📋 Phase 2: Form Validation")
        print("-" * 40)
        
        # Test 4: Form Creation
        try:
            form = NoteUploadForm()
            print("   ✅ Form instantiation: WORKING")
        except Exception as e:
            print(f"   ❌ Form instantiation: FAILED - {e}")
            return False
        
        # Test 5: Form Data Population
        try:
            form.title.data = "Test Upload"
            form.subject_code.data = "TEST101"
            form.subject_name.data = "Test Subject"
            form.note_type.data = "lecture"
            form.is_public.data = True
            form.allows_downloads.data = True
            print("   ✅ Form data population: WORKING")
        except Exception as e:
            print(f"   ❌ Form data population: FAILED - {e}")
            return False
        
        print("\\n📋 Phase 3: PDF Processing Pipeline")
        print("-" * 40)
        
        # Test 6: PDF Creation
        try:
            test_pdf = create_test_pdf()
            mock_file = MockFile(test_pdf, "test_upload.pdf")
            print("   ✅ Test PDF creation: WORKING")
        except Exception as e:
            print(f"   ❌ Test PDF creation: FAILED - {e}")
            return False
        
        # Test 7: PDF Validation
        try:
            validation_errors = pdf_manager.validate_pdf_file(mock_file)
            if validation_errors:
                print(f"   ❌ PDF validation: FAILED - {validation_errors}")
                return False
            else:
                print("   ✅ PDF validation: WORKING")
        except Exception as e:
            print(f"   ❌ PDF validation: FAILED - {e}")
            return False
        
        # Test 8: PDF Processing
        try:
            mock_file.seek(0)  # Reset file pointer
            result = pdf_manager.save_pdf_file(mock_file)
            if result.get('success'):
                print("   ✅ PDF processing: WORKING")
                print(f"      - File saved: {result.get('filename')}")
                print(f"      - File size: {result.get('file_size')} bytes")
                print(f"      - Page count: {result.get('page_count', 0)}")
            else:
                print(f"   ❌ PDF processing: FAILED - {result.get('errors')}")
                return False
        except Exception as e:
            print(f"   ❌ PDF processing: FAILED - {e}")
            return False
        
        print("\\n📋 Phase 4: Database Operations")
        print("-" * 40)
        
        # Test 9: Get Test User
        try:
            test_user = User.query.first()
            if not test_user:
                print("   ⚠️  No users found in database")
                # Create a test user if needed
                from werkzeug.security import generate_password_hash
                test_user = User(
                    username='testuser',
                    email='test@example.com',
                    password_hash=generate_password_hash('password')
                )
                db.session.add(test_user)
                db.session.commit()
                print("   ✅ Test user created")
            else:
                print(f"   ✅ Test user found: {test_user.username}")
        except Exception as e:
            print(f"   ❌ User operations: FAILED - {e}")
            return False
        
        # Test 10: Note Creation
        try:
            test_note = Note(
                title="Diagnostic Test Note",
                description="Test note for upload diagnostic",
                subject_code="TEST101",
                subject_name="Test Subject",
                semester="1",
                academic_year="2024-25",
                professor="",
                unit_number=1,
                unit_name="Test Unit",
                chapter="",
                topic="",
                is_lab_note=False,
                note_type="lecture",
                difficulty_level="intermediate",
                note_quality="good",
                file_format="pdf",
                file_path=result.get('file_path'),
                file_size=result.get('file_size'),
                page_count=result.get('page_count', 0),
                pdf_thumbnail=result.get('thumbnail_path'),
                pdf_preview_pages=result.get('preview_pages', []),
                is_searchable_pdf=result.get('is_searchable', False),
                tags=[],
                is_public=True,
                allows_downloads=True,
                allows_annotations=True,
                author_id=test_user.id
            )
            
            db.session.add(test_note)
            db.session.commit()
            
            print("   ✅ Note creation: WORKING")
            print(f"      - Note ID: {test_note.id}")
            
            # Cleanup test note
            db.session.delete(test_note)
            db.session.commit()
            print("   ✅ Test note cleaned up")
            
        except Exception as e:
            db.session.rollback()
            print(f"   ❌ Note creation: FAILED - {e}")
            import traceback
            print(f"      Full error: {traceback.format_exc()}")
            return False
        
        print("\\n" + "=" * 70)
        print("🎉 DIAGNOSTIC COMPLETE: All systems operational!")
        print("\\n🔍 If upload still fails, check:")
        print("   • Browser console for JavaScript errors")
        print("   • Form CSRF token validation")
        print("   • User session authentication")
        print("   • Network connectivity during upload")
        print("   • File size limits in web server config")
        
        return True

if __name__ == "__main__":
    comprehensive_upload_test()