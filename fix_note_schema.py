#!/usr/bin/env python3
"""
Fix Note Table Schema - Remove Legacy Subject Field
Senior Developer Solution: Clean up database schema mismatch
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db
from sqlalchemy import text

def fix_note_schema():
    """Remove the legacy 'subject' field that's causing the upload error"""
    app = create_app()
    
    with app.app_context():
        print("🔧 SENIOR DEV FIX: Removing legacy 'subject' field from note table...")
        
        try:
            # First, check if there's any data in the subject field we need to preserve
            result = db.session.execute(text("SELECT COUNT(*) as total, COUNT(subject) as with_subject FROM note"))
            row = result.fetchone()
            total_notes = row[0]
            notes_with_subject = row[1]
            
            print(f"📊 Analysis: {total_notes} total notes, {notes_with_subject} with subject data")
            
            if notes_with_subject > 0:
                print("🔄 Migrating existing subject data to subject_name field...")
                # Migrate existing subject data to subject_name if it's empty
                migration_sql = """
                UPDATE note 
                SET subject_name = COALESCE(subject_name, subject, 'General Subject'),
                    subject_code = COALESCE(subject_code, 'GEN001')
                WHERE subject_name IS NULL OR subject_name = ''
                """
                result = db.session.execute(text(migration_sql))
                print(f"✅ Migrated {result.rowcount} records")
            
            # Now remove the legacy subject column
            print("🗑️ Removing legacy 'subject' column...")
            db.session.execute(text("ALTER TABLE note DROP COLUMN subject"))
            
            # Commit the changes
            db.session.commit()
            
            print("✅ SUCCESS: Legacy 'subject' field removed!")
            print("📝 The Note model now matches the database schema.")
            print("🚀 Note uploads should work properly now.")
            
            # Verify the fix
            result = db.session.execute(text("DESCRIBE note"))
            columns = [col[0] for col in result.fetchall()]
            
            if 'subject' not in columns:
                print("✅ VERIFICATION: 'subject' field successfully removed")
            else:
                print("❌ VERIFICATION FAILED: 'subject' field still exists")
                return False
                
            return True
            
        except Exception as e:
            print(f"❌ ERROR during schema fix: {e}")
            db.session.rollback()
            
            # Alternative solution: Add default value to existing field
            print("🔄 FALLBACK: Adding default value to existing 'subject' field...")
            try:
                db.session.execute(text("ALTER TABLE note MODIFY COLUMN subject VARCHAR(100) DEFAULT 'General'"))
                db.session.commit()
                print("✅ FALLBACK SUCCESS: Added default value to 'subject' field")
                print("📝 Note: You should add 'subject' field to the Note model or remove this field later")
                return True
            except Exception as fallback_error:
                print(f"❌ FALLBACK FAILED: {fallback_error}")
                db.session.rollback()
                return False

if __name__ == "__main__":
    success = fix_note_schema()
    if success:
        print("\n🎉 SCHEMA FIX COMPLETED! Try uploading notes again.")
    else:
        print("\n💡 MANUAL ACTION NEEDED: Check database permissions or contact DBA.")