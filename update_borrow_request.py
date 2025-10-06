#!/usr/bin/env python3
"""
Update BorrowRequest Table Script
Updates the borrow_request table to match the enhanced model
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db
from sqlalchemy import text

def update_borrow_request_table():
    """Update borrow_request table to match enhanced model"""
    app = create_app()
    
    with app.app_context():
        print("🔧 Updating borrow_request table schema...")
        
        # Get current columns
        result = db.session.execute(text("DESCRIBE borrow_request"))
        current_columns = {row[0] for row in result}
        print(f"Current borrow_request columns: {sorted(current_columns)}")
        
        # Define new columns to add
        new_columns = {
            'urgency_level': 'VARCHAR(20) DEFAULT "normal"',
            'purpose': 'TEXT',
            'pickup_method': 'VARCHAR(50) DEFAULT "campus_pickup"',
            'meetup_location': 'VARCHAR(255)',
            'agreement_accepted': 'BOOLEAN DEFAULT FALSE',
            'preferred_pickup_date': 'DATE',
            'approved_date': 'TIMESTAMP NULL',
            'pickup_date': 'TIMESTAMP NULL',
            'expected_return_date': 'DATE',
            'deposit_paid': 'DECIMAL(10,2) DEFAULT 0.00',
            'late_fee': 'DECIMAL(10,2) DEFAULT 0.00',
            'damage_fee': 'DECIMAL(10,2) DEFAULT 0.00',
            'rejection_reason': 'TEXT',
            'priority': 'INTEGER DEFAULT 1',
            'estimated_return_date': 'DATE',
            'actual_return_date': 'DATE',
            'return_condition': 'TEXT',
            'late_fees': 'DECIMAL(10,2) DEFAULT 0.00',
            'damage_reported': 'BOOLEAN DEFAULT FALSE',
            'damage_description': 'TEXT',
            'satisfaction_rating': 'INTEGER',
            'borrower_notes': 'TEXT',
            'owner_notes': 'TEXT'
        }
        
        # Add missing columns
        added_columns = []
        for column_name, column_def in new_columns.items():
            if column_name not in current_columns:
                try:
                    sql = f"ALTER TABLE borrow_request ADD COLUMN {column_name} {column_def}"
                    print(f"Adding column: {column_name}")
                    db.session.execute(text(sql))
                    added_columns.append(column_name)
                except Exception as e:
                    print(f"Error adding column {column_name}: {e}")
        
        # Update existing columns if needed
        try:
            # Ensure request_date has correct type
            if 'request_date' in current_columns:
                db.session.execute(text("ALTER TABLE borrow_request MODIFY COLUMN request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP"))
                print("Updated request_date column")
        except Exception as e:
            print(f"Error updating request_date: {e}")
        
        # Commit changes
        db.session.commit()
        print(f"✅ Successfully added {len(added_columns)} new columns: {added_columns}")
        
        # Verify the update
        result = db.session.execute(text("DESCRIBE borrow_request"))
        final_columns = {row[0] for row in result}
        print(f"Final borrow_request columns: {sorted(final_columns)}")
        
        print("🎉 BorrowRequest table update completed!")

if __name__ == "__main__":
    update_borrow_request_table()