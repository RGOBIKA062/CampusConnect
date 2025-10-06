"""
Professional PDF Manager for Notes Sharing
Handles PDF uploads, processing, thumbnails, and text extraction
"""

import os
import secrets
from datetime import datetime
from flask import current_app, url_for
from werkzeug.utils import secure_filename
import mimetypes

try:
    from PyPDF2 import PdfReader
    from PIL import Image, ImageDraw
    import fitz  # PyMuPDF for better PDF processing
    PDF_PROCESSING_AVAILABLE = True
except ImportError:
    PDF_PROCESSING_AVAILABLE = False
    print("Warning: PDF processing libraries not available. Install PyPDF2, Pillow, and PyMuPDF for full functionality.")

class ProfessionalPDFManager:
    """
    Professional PDF management system with:
    - PDF validation and processing
    - Thumbnail generation
    - Text extraction for search
    - Preview page generation
    - Secure file handling
    """
    
    ALLOWED_EXTENSIONS = {'pdf'}
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    UPLOAD_FOLDER = 'static/uploads/notes'
    THUMBNAIL_SIZE = (300, 400)
    PREVIEW_SIZE = (800, 1000)
    
    def __init__(self):
        self._initialized = False
    
    def ensure_upload_directory(self):
        """Ensure upload directories exist"""
        if self._initialized:
            return
        
        try:
            from flask import current_app
            base_path = os.path.join(current_app.root_path, self.UPLOAD_FOLDER)
        except RuntimeError:
            base_path = self.UPLOAD_FOLDER
        
        # Create subdirectories
        subdirs = ['pdfs', 'thumbnails', 'previews', 'temp']
        for subdir in subdirs:
            dir_path = os.path.join(base_path, subdir)
            try:
                os.makedirs(dir_path, exist_ok=True)
                # Test write permissions
                test_file = os.path.join(dir_path, '.test_write')
                with open(test_file, 'w') as f:
                    f.write('test')
                os.remove(test_file)
            except PermissionError as e:
                raise Exception(f"Permission denied creating directory {dir_path}: {str(e)}")
            except Exception as e:
                raise Exception(f"Failed to create directory {dir_path}: {str(e)}")
        
        self._initialized = True
    
    @staticmethod
    def allowed_file(filename):
        """Check if file is a valid PDF"""
        return ('.' in filename and 
                filename.rsplit('.', 1)[1].lower() in ProfessionalPDFManager.ALLOWED_EXTENSIONS)
    
    def validate_pdf_file(self, file):
        """Comprehensive PDF file validation"""
        errors = []
        
        if not file:
            errors.append("No file provided")
            return errors
        
        if not file.filename:
            errors.append("No filename provided")
            return errors
        
        if not self.allowed_file(file.filename):
            errors.append("File must be a PDF")
        
        # Check file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if file_size > self.MAX_FILE_SIZE:
            errors.append(f"File too large. Maximum size: {self.MAX_FILE_SIZE // (1024*1024)}MB")
        
        if file_size == 0:
            errors.append("File is empty")
        
        # Validate MIME type
        mime_type, _ = mimetypes.guess_type(file.filename)
        if mime_type != 'application/pdf':
            errors.append("Invalid file type. Please upload a valid PDF file.")
        
        return errors
    
    def generate_secure_filename(self, original_filename):
        """Generate secure, unique filename"""
        if not original_filename:
            return None
        
        # Get file extension
        ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'pdf'
        
        # Generate unique filename
        unique_id = secrets.token_hex(16)
        timestamp = datetime.now().strftime('%Y%m%d')
        
        return f"{timestamp}_{unique_id}.{ext}"
    
    def save_pdf_file(self, file, note_id=None):
        """
        Save PDF file and generate metadata
        
        Args:
            file: Uploaded file object
            note_id: ID of the note this PDF belongs to
            
        Returns:
            dict: PDF metadata including file path, size, page count, etc.
        """
        try:
            self.ensure_upload_directory()
        except Exception as e:
            return {'success': False, 'errors': [f'Failed to create upload directories: {str(e)}']}
        
        # Validate file
        validation_errors = self.validate_pdf_file(file)
        if validation_errors:
            return {'success': False, 'errors': validation_errors}
        
        try:
            # Generate secure filename
            filename = self.generate_secure_filename(file.filename)
            if not filename:
                return {'success': False, 'errors': ['Failed to generate filename']}
            
            # Ensure we have Flask app context
            try:
                from flask import current_app
                base_path = os.path.join(current_app.root_path, self.UPLOAD_FOLDER)
            except RuntimeError:
                # Fallback if no app context
                base_path = self.UPLOAD_FOLDER
            
            # Create PDF directory if it doesn't exist
            pdf_dir = os.path.join(base_path, 'pdfs')
            os.makedirs(pdf_dir, exist_ok=True)
            
            # Save file
            file_path = os.path.join(pdf_dir, filename)
            file.save(file_path)
            
            # Verify file was saved
            if not os.path.exists(file_path):
                return {'success': False, 'errors': ['File was not saved successfully']}
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Process PDF metadata
            metadata = {
                'success': True,
                'filename': filename,
                'original_name': file.filename,
                'file_path': f'uploads/notes/pdfs/{filename}',
                'file_size': file_size,
                'note_id': note_id,
                'upload_date': datetime.utcnow().isoformat(),
                'page_count': 0,
                'is_searchable': False,
                'thumbnail_path': None,
                'preview_pages': [],
                'text_content': None
            }
            
            # Process PDF if libraries are available
            if PDF_PROCESSING_AVAILABLE:
                pdf_info = self._process_pdf(file_path, filename)
                metadata.update(pdf_info)
            else:
                # Basic fallback processing
                metadata['page_count'] = self._get_page_count_fallback(file_path)
            
            return metadata
            
        except Exception as e:
            current_app.logger.error(f"Error saving PDF: {str(e)}")
            return {'success': False, 'errors': [f'Error processing PDF: {str(e)}']}
    
    def _process_pdf(self, file_path, filename):
        """Process PDF with advanced libraries"""
        try:
            # Open PDF with PyMuPDF for better processing
            doc = fitz.open(file_path)
            
            result = {
                'page_count': len(doc),
                'is_searchable': False,
                'text_content': '',
                'thumbnail_path': None,
                'preview_pages': []
            }
            
            # Extract text and check if PDF is searchable
            full_text = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    result['is_searchable'] = True
                    full_text.append(text)
            
            result['text_content'] = '\\n'.join(full_text)
            
            # Generate thumbnail from first page
            if len(doc) > 0:
                thumbnail_path = self._generate_thumbnail(doc, filename)
                result['thumbnail_path'] = thumbnail_path
            
            # Generate preview pages (first 3 pages)
            preview_pages = []
            for page_num in range(min(3, len(doc))):
                preview_path = self._generate_preview_page(doc, filename, page_num)
                if preview_path:
                    preview_pages.append({
                        'page_number': page_num + 1,
                        'preview_path': preview_path
                    })
            
            result['preview_pages'] = preview_pages
            
            doc.close()
            return result
            
        except Exception as e:
            current_app.logger.error(f"Error processing PDF {filename}: {str(e)}")
            return {
                'page_count': 0,
                'is_searchable': False,
                'text_content': '',
                'thumbnail_path': None,
                'preview_pages': []
            }
    
    def _get_page_count_fallback(self, file_path):
        """Fallback method to get page count without advanced libraries"""
        try:
            if PDF_PROCESSING_AVAILABLE:
                reader = PdfReader(file_path)
                return len(reader.pages)
            return 0
        except:
            return 0
    
    def _generate_thumbnail(self, doc, filename):
        """Generate thumbnail from first page"""
        try:
            base_path = os.path.join(current_app.root_path, self.UPLOAD_FOLDER, 'thumbnails')
            
            # Generate thumbnail filename
            thumbnail_filename = f"thumb_{filename.rsplit('.', 1)[0]}.png"
            thumbnail_path = os.path.join(base_path, thumbnail_filename)
            
            # Get first page
            page = doc[0]
            
            # Render page as image
            mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better quality
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            
            # Resize to thumbnail size
            img.thumbnail(self.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
            
            # Save thumbnail
            img.save(thumbnail_path, 'PNG', optimize=True)
            
            return f'uploads/notes/thumbnails/{thumbnail_filename}'
            
        except Exception as e:
            current_app.logger.error(f"Error generating thumbnail for {filename}: {str(e)}")
            return None
    
    def _generate_preview_page(self, doc, filename, page_num):
        """Generate preview image for specific page"""
        try:
            base_path = os.path.join(current_app.root_path, self.UPLOAD_FOLDER, 'previews')
            
            # Generate preview filename
            preview_filename = f"preview_{filename.rsplit('.', 1)[0]}_page_{page_num + 1}.png"
            preview_path = os.path.join(base_path, preview_filename)
            
            # Get page
            page = doc[page_num]
            
            # Render page as image
            mat = fitz.Matrix(1.5, 1.5)  # 1.5x zoom for preview
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            
            # Resize to preview size
            img.thumbnail(self.PREVIEW_SIZE, Image.Resampling.LANCZOS)
            
            # Save preview
            img.save(preview_path, 'PNG', optimize=True)
            
            return f'uploads/notes/previews/{preview_filename}'
            
        except Exception as e:
            current_app.logger.error(f"Error generating preview for {filename} page {page_num}: {str(e)}")
            return None
    
    def delete_pdf_files(self, filename):
        """Delete PDF and associated files"""
        try:
            base_path = os.path.join(current_app.root_path, self.UPLOAD_FOLDER)
            
            # Delete main PDF
            pdf_path = os.path.join(base_path, 'pdfs', filename)
            if os.path.exists(pdf_path):
                os.remove(pdf_path)
            
            # Delete thumbnail
            base_name = filename.rsplit('.', 1)[0]
            thumbnail_path = os.path.join(base_path, 'thumbnails', f"thumb_{base_name}.png")
            if os.path.exists(thumbnail_path):
                os.remove(thumbnail_path)
            
            # Delete preview pages
            preview_dir = os.path.join(base_path, 'previews')
            if os.path.exists(preview_dir):
                for file in os.listdir(preview_dir):
                    if file.startswith(f"preview_{base_name}_"):
                        os.remove(os.path.join(preview_dir, file))
            
            return True
            
        except Exception as e:
            current_app.logger.error(f"Error deleting PDF files for {filename}: {str(e)}")
            return False
    
    def get_pdf_url(self, filename):
        """Get URL for PDF file"""
        if not filename:
            return None
        return url_for('static', filename=f'uploads/notes/pdfs/{filename}')
    
    def get_thumbnail_url(self, filename):
        """Get URL for thumbnail"""
        if not filename:
            return url_for('static', filename='images/default-pdf-thumb.png')
        
        base_name = filename.rsplit('.', 1)[0]
        return url_for('static', filename=f'uploads/notes/thumbnails/thumb_{base_name}.png')

# Global instance
pdf_manager = ProfessionalPDFManager()

# Add missing import
import io