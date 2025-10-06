#!/usr/bin/env python3
"""
Database Schema Update Script
Updates the database schema to match the enhanced Item model
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Item
from sqlalchemy import text

def update_database_schema():
    """Update database schema to match enhanced models"""
    app = create_app()
    
    with app.app_context():
        print("🔧 Updating database schema...")
        
        # Get current columns
        result = db.session.execute(text("DESCRIBE item"))
        current_columns = {row[0] for row in result}
        print(f"Current columns: {sorted(current_columns)}")
        
        # Define new columns to add
        new_columns = {
            'serial_number': 'VARCHAR(100)',
            'purchase_date': 'DATE',
            'estimated_value': 'DECIMAL(10,2)',
            'original_price': 'DECIMAL(10,2)',
            'tags': 'TEXT',
            'specifications': 'TEXT',
            'accessories_included': 'TEXT',
            'max_borrow_days': 'INTEGER DEFAULT 30',
            'min_borrow_days': 'INTEGER DEFAULT 1',
            'deposit_amount': 'DECIMAL(10,2) DEFAULT 0.00',
            'replacement_cost': 'DECIMAL(10,2)',
            'pickup_location': 'VARCHAR(255)',
            'is_delivery_available': 'BOOLEAN DEFAULT FALSE',
            'delivery_radius': 'INTEGER',
            'delivery_fee': 'DECIMAL(10,2)',
            'primary_image': 'VARCHAR(255)',
            'images': 'TEXT',
            'image_metadata': 'TEXT',
            'view_count': 'INTEGER DEFAULT 0',
            'borrow_count': 'INTEGER DEFAULT 0',
            'wishlist_count': 'INTEGER DEFAULT 0',
            'status': 'VARCHAR(20) DEFAULT "available"',
            'featured': 'BOOLEAN DEFAULT FALSE',
            'last_updated': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
            'last_borrowed': 'TIMESTAMP NULL'
        }
        
        # Add missing columns
        added_columns = []
        for column_name, column_def in new_columns.items():
            if column_name not in current_columns:
                try:
                    sql = f"ALTER TABLE item ADD COLUMN {column_name} {column_def}"
                    print(f"Adding column: {column_name}")
                    db.session.execute(text(sql))
                    added_columns.append(column_name)
                except Exception as e:
                    print(f"Error adding column {column_name}: {e}")
        
        # Update existing columns if needed
        try:
            # Ensure date_posted exists and has correct type
            if 'date_posted' in current_columns:
                db.session.execute(text("ALTER TABLE item MODIFY COLUMN date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP"))
                print("Updated date_posted column")
        except Exception as e:
            print(f"Error updating date_posted: {e}")
        
        # Commit changes
        db.session.commit()
        print(f"✅ Successfully added {len(added_columns)} new columns: {added_columns}")
        
        # Verify the update
        result = db.session.execute(text("DESCRIBE item"))
        final_columns = {row[0] for row in result}
        print(f"Final columns: {sorted(final_columns)}")
        
        print("🎉 Database schema update completed!")

if __name__ == "__main__":
    update_database_schema()