"""
Database Migration Script for Enhanced Notes Sharing
Adds missing columns to existing note table
"""

from app import create_app, db
from sqlalchemy import text
import sys

def migrate_database():
    """Add missing columns to existing note table"""
    app = create_app()
    
    with app.app_context():
        try:
            print("🔄 Migrating database schema for enhanced notes sharing...")
            
            # List of columns to add
            columns_to_add = [
                # Enhanced Academic Information
                "ADD COLUMN subject_code VARCHAR(20) AFTER description",
                "ADD COLUMN subject_name VARCHAR(200) AFTER subject_code",
                
                # Unit and Lab Organization
                "ADD COLUMN unit_number INTEGER AFTER professor",
                "ADD COLUMN unit_name VARCHAR(200) AFTER unit_number",
                "ADD COLUMN is_lab_note BOOLEAN DEFAULT FALSE AFTER topic",
                "ADD COLUMN experiment_number INTEGER AFTER is_lab_note",
                "ADD COLUMN experiment_title VARCHAR(200) AFTER experiment_number",
                "ADD COLUMN lab_session_date DATE AFTER experiment_title",
                
                # Enhanced PDF Support
                "ADD COLUMN page_count INTEGER AFTER file_size",
                "ADD COLUMN pdf_thumbnail VARCHAR(500) AFTER page_count",
                "ADD COLUMN pdf_preview_pages JSON AFTER pdf_thumbnail",
                "ADD COLUMN is_searchable_pdf BOOLEAN DEFAULT FALSE AFTER pdf_preview_pages",
                
                # Enhanced ratings and stats
                "ADD COLUMN bookmark_count INTEGER DEFAULT 0 AFTER view_count",
                "ADD COLUMN note_quality VARCHAR(20) AFTER difficulty_level",
                
                # Enhanced sharing
                "ADD COLUMN sharing_permissions JSON AFTER access_level",
                "ADD COLUMN allows_annotations BOOLEAN DEFAULT TRUE AFTER sharing_permissions",
                "ADD COLUMN allows_downloads BOOLEAN DEFAULT TRUE AFTER allows_annotations",
                "ADD COLUMN allows_comments BOOLEAN DEFAULT TRUE AFTER allows_downloads",
                "ADD COLUMN last_accessed DATETIME AFTER last_updated"
            ]
            
            # Check which columns already exist
            result = db.session.execute(text("DESCRIBE note"))
            existing_columns = [row[0] for row in result.fetchall()]
            
            # Add missing columns one by one
            for column_sql in columns_to_add:
                column_name = column_sql.split()[2]  # Extract column name
                if column_name not in existing_columns:
                    try:
                        db.session.execute(text(f"ALTER TABLE note {column_sql}"))
                        print(f"✅ Added column: {column_name}")
                    except Exception as e:
                        print(f"⚠️  Column {column_name} might already exist or error: {str(e)}")
            
            # Add indexes for better performance
            indexes_to_add = [
                "CREATE INDEX IF NOT EXISTS idx_note_subject_code ON note(subject_code)",
                "CREATE INDEX IF NOT EXISTS idx_note_is_lab_note ON note(is_lab_note)",
                "CREATE INDEX IF NOT EXISTS idx_note_unit_number ON note(unit_number)"
            ]
            
            for index_sql in indexes_to_add:
                try:
                    db.session.execute(text(index_sql))
                    print(f"✅ Added index: {index_sql.split()[5]}")
                except Exception as e:
                    print(f"⚠️  Index might already exist: {str(e)}")
            
            # Update existing notes with default values
            update_queries = [
                "UPDATE note SET subject_code = 'GEN001' WHERE subject_code IS NULL",
                "UPDATE note SET subject_name = subject WHERE subject_name IS NULL AND subject IS NOT NULL",
                "UPDATE note SET is_lab_note = FALSE WHERE is_lab_note IS NULL",
                "UPDATE note SET allows_annotations = TRUE WHERE allows_annotations IS NULL",
                "UPDATE note SET allows_downloads = TRUE WHERE allows_downloads IS NULL",
                "UPDATE note SET allows_comments = TRUE WHERE allows_comments IS NULL",
                "UPDATE note SET bookmark_count = 0 WHERE bookmark_count IS NULL"
            ]
            
            for update_sql in update_queries:
                try:
                    result = db.session.execute(text(update_sql))
                    if result.rowcount > 0:
                        print(f"✅ Updated {result.rowcount} existing records")
                except Exception as e:
                    print(f"⚠️  Update query issue: {str(e)}")
            
            db.session.commit()
            
            # Create new tables if they don't exist
            db.create_all()
            print("✅ Created additional tables successfully!")
            
            print("🎉 Database migration completed successfully!")
            
        except Exception as e:
            print(f"❌ Error during migration: {str(e)}")
            db.session.rollback()
            sys.exit(1)

if __name__ == '__main__':
    migrate_database()