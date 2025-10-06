#!/usr/bin/env python3
"""
Check Note Table Schema
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db
from sqlalchemy import text

def check_note_schema():
    """Check the current structure of the note table"""
    app = create_app()
    
    with app.app_context():
        print("🔍 Checking note table structure...")
        
        try:
            # Get current columns
            result = db.session.execute(text("DESCRIBE note"))
            columns = result.fetchall()
            
            print(f"\n📋 Note table has {len(columns)} columns:")
            print("-" * 80)
            print(f"{'Column':<25} {'Type':<20} {'Null':<8} {'Default':<15} {'Extra'}")
            print("-" * 80)
            
            subject_found = False
            for col in columns:
                column_name = col[0]
                if column_name == 'subject':
                    subject_found = True
                    print(f"{'🔴 ' + column_name:<25} {col[1]:<20} {col[2]:<8} {str(col[4] or ''):<15} {col[5] or ''}")
                else:
                    print(f"{column_name:<25} {col[1]:<20} {col[2]:<8} {str(col[4] or ''):<15} {col[5] or ''}")
            
            if subject_found:
                print(f"\n❌ PROBLEM FOUND: 'subject' field still exists in database!")
                print("   This field is not defined in the current Note model but has NOT NULL constraint.")
                print("   Solution: Either add 'subject' field to model or remove from database.")
            else:
                print(f"\n✅ No 'subject' field found in database structure.")
                
        except Exception as e:
            print(f"❌ Error checking schema: {e}")

if __name__ == "__main__":
    check_note_schema()