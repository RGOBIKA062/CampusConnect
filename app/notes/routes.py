"""
Enhanced Notes Sharing Routes
Professional implementation with PDF processing and categorization
"""

from flask import (render_template, redirect, url_for, flash, request, 
                  jsonify, current_app, abort, send_file)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import or_, func, desc, and_
from datetime import datetime
import os

from app.notes import bp
from app.models import (Note, Subject, NoteComment, NoteRating, NoteDownload, 
                       NoteBookmark, NoteAnnotation, User, db)
from app.notes.forms import (NoteUploadForm, NoteSearchForm, NoteAnnotationForm, 
                            NoteCommentForm, NoteRatingForm)
from app.utils.pdf_manager import pdf_manager

@bp.route('/')
@bp.route('/index')
def index():
    """Enhanced Notes sharing main page with search and categorization"""
    search_form = NoteSearchForm()
    
    # Get search parameters
    search_query = request.args.get('search', '').strip()
    subject_code = request.args.get('subject_code', '')
    semester = request.args.get('semester', '')
    note_type = request.args.get('note_type', '')
    is_lab_note = request.args.get('is_lab_note', '')
    difficulty_level = request.args.get('difficulty_level', '')
    sort_by = request.args.get('sort', 'newest')
    
    # Base query for public notes
    query = Note.query.filter(Note.is_public == True)
    
    # Apply search filters
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            query = query.filter(or_(
                Note.title.ilike(f'%{term}%'),
                Note.description.ilike(f'%{term}%'),
                Note.subject_code.ilike(f'%{term}%'),
                Note.subject_name.ilike(f'%{term}%'),
                Note.topic.ilike(f'%{term}%'),
                Note.experiment_title.ilike(f'%{term}%')
            ))
    
    if subject_code:
        query = query.filter(Note.subject_code == subject_code)
    
    if semester:
        query = query.filter(Note.semester == semester)
    
    if note_type:
        query = query.filter(Note.note_type == note_type)
    
    if is_lab_note == 'true':
        query = query.filter(Note.is_lab_note == True)
    elif is_lab_note == 'false':
        query = query.filter(Note.is_lab_note == False)
    
    if difficulty_level:
        query = query.filter(Note.difficulty_level == difficulty_level)
    
    # Apply sorting
    if sort_by == 'newest':
        query = query.order_by(desc(Note.date_uploaded))
    elif sort_by == 'oldest':
        query = query.order_by(Note.date_uploaded)
    elif sort_by == 'most_downloaded':
        query = query.order_by(desc(Note.download_count))
    elif sort_by == 'highest_rated':
        query = query.order_by(desc(Note.rating))
    elif sort_by == 'title':
        query = query.order_by(Note.title)
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    per_page = 12
    notes = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    # Get featured/recent notes for hero section
    featured_notes = Note.query.filter(
        Note.is_public == True
    ).order_by(desc(Note.rating), desc(Note.download_count)).limit(3).all()
    
    # Get categories for filter dropdown
    subjects_with_counts = db.session.query(
        Note.subject_code,
        Note.subject_name,
        func.count(Note.id).label('count')
    ).filter(
        Note.is_public == True
    ).group_by(Note.subject_code, Note.subject_name).all()
    
    # Update form choices with available subjects
    subject_choices = [('', 'All Subjects')]
    for subject in subjects_with_counts:
        subject_choices.append((subject.subject_code, f"{subject.subject_code} - {subject.subject_name} ({subject.count})"))
    search_form.subject_code.choices = subject_choices
    
    # Statistics
    stats = {
        'total_notes': Note.query.filter(Note.is_public == True).count(),
        'total_subjects': len(subjects_with_counts),
        'lab_notes': Note.query.filter(Note.is_lab_note == True, Note.is_public == True).count(),
        'total_downloads': db.session.query(func.sum(Note.download_count)).scalar() or 0
    }
    
    return render_template('notes/index.html',
                         title='📚 Notes Sharing Hub',
                         notes=notes,
                         featured_notes=featured_notes,
                         subjects_with_counts=subjects_with_counts,
                         stats=stats,
                         search_form=search_form,
                         # Pass search parameters for form population
                         search_query=search_query,
                         selected_subject=subject_code,
                         selected_semester=semester,
                         selected_note_type=note_type,
                         selected_is_lab=is_lab_note,
                         selected_difficulty=difficulty_level,
                         sort_by=sort_by)

@bp.route('/test-upload-debug')
@login_required
def test_upload_debug():
    """Debug endpoint to test upload functionality"""
    import tempfile
    from io import BytesIO
    
    # Create a simple test PDF
    test_pdf_content = b"""%PDF-1.4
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
>>
endobj

xref
0 4
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
trailer
<<
/Size 4
/Root 1 0 R
>>
startxref
178
%%EOF"""
    
    class MockFile:
        def __init__(self, content, filename):
            self.content = BytesIO(content)
            self.filename = filename
        
        def save(self, path):
            with open(path, 'wb') as f:
                self.content.seek(0)
                f.write(self.content.read())
        
        def seek(self, pos, whence=0):
            return self.content.seek(pos, whence)
        
        def tell(self):
            return self.content.tell()
    
    try:
        # Test PDF processing
        mock_file = MockFile(test_pdf_content, "debug_test.pdf")
        result = pdf_manager.save_pdf_file(mock_file)
        
        if result.get('success'):
            # Test note creation
            test_note = Note(
                title="Debug Test Note",
                description="Automated debug test",
                subject_code="DEBUG101",
                subject_name="Debug Subject",
                semester="1",
                academic_year="2024-25",
                professor="",
                unit_number=1,
                unit_name="Debug Unit",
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
                author_id=current_user.id
            )
            
            db.session.add(test_note)
            db.session.commit()
            
            # Clean up test note
            db.session.delete(test_note)
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'message': 'Upload pipeline test completed successfully',
                'pdf_result': result
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'PDF processing failed',
                'errors': result.get('errors')
            })
    
    except Exception as e:
        db.session.rollback()
        import traceback
        return jsonify({
            'status': 'error',
            'message': str(e),
            'traceback': traceback.format_exc()
        })

@bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_note():
    """Enhanced note upload with simplified workflow"""
    form = NoteUploadForm()
    
    if form.validate_on_submit():
        current_app.logger.info(f"Upload attempt by user {current_user.id}: {form.file.data.filename if form.file.data else 'No file'}")
        
        try:
            # Validate required fields
            if not form.file.data:
                flash('❌ Please select a file to upload.', 'error')
                return render_template('notes/upload.html', form=form)
            
            if not form.title.data or not form.subject_code.data or not form.subject_name.data:
                flash('❌ Please fill in all required fields.', 'error')
                return render_template('notes/upload.html', form=form)
            
            current_app.logger.info(f"Processing PDF file: {form.file.data.filename}")
            
            # Process PDF file
            pdf_metadata = pdf_manager.save_pdf_file(
                file=form.file.data,
                note_id=None  # Will be set after note creation
            )
            
            current_app.logger.info(f"PDF processing result: {pdf_metadata.get('success', False)}")
            
            if not pdf_metadata.get('success'):
                errors = pdf_metadata.get('errors', ['Unknown PDF processing error'])
                current_app.logger.error(f"PDF processing failed: {errors}")
                for error in errors:
                    flash(f'❌ {error}', 'error')
                return render_template('notes/upload.html', form=form)
            
            # Create new note with simplified fields
            note = Note(
                title=form.title.data,
                description=form.description.data or '',
                subject_code=form.subject_code.data.upper(),
                subject_name=form.subject_name.data,
                semester=form.semester.data or '',
                academic_year=form.academic_year.data or '',
                professor='',  # Removed field
                unit_number=form.unit_number.data,
                unit_name=form.unit_name.data or '',
                chapter='',  # Removed field
                topic='',  # Removed field
                is_lab_note=form.is_lab_note.data or False,
                experiment_number=form.experiment_number.data if form.is_lab_note.data else None,
                experiment_title=form.experiment_title.data if form.is_lab_note.data else '',
                lab_session_date=form.lab_session_date.data if form.is_lab_note.data else None,
                note_type=form.note_type.data or 'lecture',
                difficulty_level='intermediate',  # Default value
                note_quality='good',  # Default value
                file_format='pdf',
                file_path=pdf_metadata.get('file_path', ''),
                file_size=pdf_metadata.get('file_size', 0),
                page_count=pdf_metadata.get('page_count', 0),
                pdf_thumbnail=pdf_metadata.get('thumbnail_path'),
                pdf_preview_pages=pdf_metadata.get('preview_pages', []),
                is_searchable_pdf=pdf_metadata.get('is_searchable', False),
                tags=[],  # Empty tags
                is_public=form.is_public.data or True,
                allows_downloads=form.allows_downloads.data or True,
                allows_annotations=True,  # Default to true
                author_id=current_user.id
            )
            
            db.session.add(note)
            db.session.commit()
            
            flash('✅ Notes uploaded successfully!', 'success')
            return redirect(url_for('notes.view_note', id=note.id))
            
        except Exception as e:
            db.session.rollback()
            import traceback
            error_details = traceback.format_exc()
            current_app.logger.error(f"Critical upload error for user {current_user.id}: {str(e)}")
            current_app.logger.error(f"Full traceback: {error_details}")
            
            # Provide specific error feedback
            if 'IntegrityError' in str(type(e)):
                flash('❌ Database constraint error. Please check your input data.', 'error')
            elif 'PermissionError' in str(e):
                flash('❌ File permission error. Please contact administrator.', 'error')
            elif 'FileNotFoundError' in str(e):
                flash('❌ Upload directory not found. Please contact administrator.', 'error')
            else:
                flash(f'❌ Upload failed: {str(e)}', 'error')
    
    else:
        # Form validation failed
        if form.errors:
            current_app.logger.warning(f"Form validation failed for user {current_user.id}: {form.errors}")
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f'❌ {field}: {error}', 'error')
    
    return render_template('notes/upload.html', form=form)

@bp.route('/note/<int:id>')
def view_note(id):
    """View individual note with PDF viewer and annotations"""
    note = Note.query.get_or_404(id)
    
    # Check if user can access this note
    if not note.is_public and (not current_user.is_authenticated or note.author_id != current_user.id):
        abort(403)
    
    # Increment view count
    note.increment_view()
    
    # Get comments
    comments = note.comments.order_by(desc(NoteComment.date_created)).all()
    
    # Get ratings
    ratings = note.ratings.order_by(desc(NoteRating.date_created)).all()
    average_rating = note.get_average_rating()
    
    # Check if current user has rated
    user_rating = None
    if current_user.is_authenticated:
        user_rating = NoteRating.query.filter_by(
            note_id=note.id, 
            user_id=current_user.id
        ).first()
    
    # Get user's annotations if any
    user_annotations = []
    if current_user.is_authenticated:
        user_annotations = NoteAnnotation.query.filter_by(
            note_id=note.id,
            user_id=current_user.id
        ).all()
    
    # Get public annotations
    public_annotations = NoteAnnotation.query.filter_by(
        note_id=note.id,
        is_public=True
    ).all()
    
    # Forms
    comment_form = NoteCommentForm()
    rating_form = NoteRatingForm()
    annotation_form = NoteAnnotationForm()
    
    # Related notes
    related_notes = Note.query.filter(
        and_(
            Note.subject_code == note.subject_code,
            Note.id != note.id,
            Note.is_public == True
        )
    ).order_by(desc(Note.rating)).limit(5).all()
    
    return render_template('notes/view_note.html',
                         note=note,
                         comments=comments,
                         ratings=ratings,
                         average_rating=average_rating,
                         user_rating=user_rating,
                         user_annotations=user_annotations,
                         public_annotations=public_annotations,
                         related_notes=related_notes,
                         comment_form=comment_form,
                         rating_form=rating_form,
                         annotation_form=annotation_form)

@bp.route('/download/<int:id>')
@login_required
def download_note(id):
    """Download note PDF"""
    note = Note.query.get_or_404(id)
    
    # Check permissions
    if not note.allows_downloads and note.author_id != current_user.id:
        flash('❌ Downloads are not allowed for this note.', 'error')
        return redirect(url_for('notes.view_note', id=id))
    
    if not note.is_public and note.author_id != current_user.id:
        abort(403)
    
    # Record download
    note.increment_download(current_user.id)
    
    # Get file path
    file_path = os.path.join(current_app.root_path, note.file_path)
    
    if not os.path.exists(file_path):
        flash('❌ File not found.', 'error')
        return redirect(url_for('notes.view_note', id=id))
    
    # Generate download filename
    safe_title = secure_filename(note.title)
    download_name = f"{note.subject_code}_{safe_title}.pdf"
    
    return send_file(file_path, as_attachment=True, download_name=download_name)

@bp.route('/bookmark/<int:id>', methods=['POST'])
@login_required
def toggle_bookmark(id):
    """Toggle bookmark for note"""
    note = Note.query.get_or_404(id)
    
    bookmark = NoteBookmark.query.filter_by(
        note_id=note.id,
        user_id=current_user.id
    ).first()
    
    if bookmark:
        db.session.delete(bookmark)
        note.bookmark_count = max(0, note.bookmark_count - 1)
        action = 'removed'
    else:
        bookmark = NoteBookmark(note_id=note.id, user_id=current_user.id)
        db.session.add(bookmark)
        note.bookmark_count += 1
        action = 'added'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'action': action,
        'bookmark_count': note.bookmark_count
    })

# Add more routes for comments, ratings, annotations...
@bp.route('/note/<int:id>/comment', methods=['POST'])
@login_required
def add_comment(id):
    """Add comment to note"""
    note = Note.query.get_or_404(id)
    
    if not note.allows_comments:
        return jsonify({'success': False, 'message': 'Comments are disabled for this note'})
    
    form = NoteCommentForm()
    if form.validate_on_submit():
        comment = NoteComment(
            note_id=note.id,
            user_id=current_user.id,
            content=form.content.data
        )
        db.session.add(comment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Comment added successfully',
            'comment': {
                'id': comment.id,
                'content': comment.content,
                'author': current_user.username,
                'date': comment.date_created.strftime('%Y-%m-%d %H:%M')
            }
        })
    
    return jsonify({'success': False, 'message': 'Invalid comment data'})

@bp.route('/note/<int:id>/rate', methods=['POST'])
@login_required
def rate_note(id):
    """Rate a note"""
    note = Note.query.get_or_404(id)
    
    # Check if user already rated
    existing_rating = NoteRating.query.filter_by(
        note_id=note.id,
        user_id=current_user.id
    ).first()
    
    form = NoteRatingForm()
    if form.validate_on_submit():
        if existing_rating:
            existing_rating.rating = float(form.rating.data)
            existing_rating.comment = form.comment.data
        else:
            rating = NoteRating(
                note_id=note.id,
                user_id=current_user.id,
                rating=float(form.rating.data),
                comment=form.comment.data
            )
            db.session.add(rating)
        
        db.session.commit()
        note.update_rating()
        
        return jsonify({
            'success': True,
            'message': 'Rating submitted successfully',
            'average_rating': note.rating
        })
    
    return jsonify({'success': False, 'message': 'Invalid rating data'})