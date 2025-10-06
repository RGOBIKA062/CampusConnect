"""
Database Update Script for Enhanced Notes Sharing
Adds new fields and tables for subject codes, units, lab experiments, and annotations
"""

from app import create_app, db
from app.models import Note, Subject, NoteBookmark, NoteAnnotation
import sys

def update_database():
    """Update database with new fields and tables"""
    app = create_app()
    
    with app.app_context():
        try:
            print("🔄 Updating database schema for enhanced notes sharing...")
            
            # Create new tables
            db.create_all()
            print("✅ Database tables created/updated successfully!")
            
            # Add some sample subjects
            sample_subjects = [
                {'subject_code': 'CS101', 'subject_name': 'Introduction to Computer Science', 'department': 'Computer Science', 'semester': 1, 'credits': 4, 'has_lab': True, 'lab_sessions': 12},
                {'subject_code': 'MATH201', 'subject_name': 'Calculus II', 'department': 'Mathematics', 'semester': 2, 'credits': 3, 'has_lab': False},
                {'subject_code': 'PHY301', 'subject_name': 'Physics III - Electromagnetism', 'department': 'Physics', 'semester': 3, 'credits': 4, 'has_lab': True, 'lab_sessions': 10},
                {'subject_code': 'ENG101', 'subject_name': 'Technical English', 'department': 'English', 'semester': 1, 'credits': 2, 'has_lab': False},
                {'subject_code': 'CHEM201', 'subject_name': 'Organic Chemistry', 'department': 'Chemistry', 'semester': 2, 'credits': 3, 'has_lab': True, 'lab_sessions': 15}
            ]
            
            for subject_data in sample_subjects:
                existing_subject = Subject.query.filter_by(subject_code=subject_data['subject_code']).first()
                if not existing_subject:
                    subject = Subject(**subject_data)
                    db.session.add(subject)
            
            db.session.commit()
            print("✅ Sample subjects added successfully!")
            
            print("🎉 Database update completed successfully!")
            print("📝 New features available:")
            print("   • Subject codes and names")
            print("   • Unit-wise organization")
            print("   • Lab experiment tracking")
            print("   • PDF annotations")
            print("   • Note bookmarks")
            print("   • Enhanced search and filtering")
            
        except Exception as e:
            print(f"❌ Error updating database: {str(e)}")
            db.session.rollback()
            sys.exit(1)

if __name__ == '__main__':
    update_database()