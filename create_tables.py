#!/usr/bin/env python3
"""
Create New Tables Script
Creates all the new tables for enhanced borrow/share functionality
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db
from sqlalchemy import text

def create_new_tables():
    """Create new tables for enhanced functionality"""
    app = create_app()
    
    with app.app_context():
        print("🔧 Creating new tables...")
        
        # Check existing tables
        result = db.session.execute(text("SHOW TABLES"))
        existing_tables = {row[0] for row in result}
        print(f"Existing tables: {sorted(existing_tables)}")
        
        # Define new tables
        tables_to_create = {
            'item_category': '''
                CREATE TABLE item_category (
                    id INTEGER PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(100) NOT NULL UNIQUE,
                    description TEXT,
                    icon VARCHAR(50),
                    color VARCHAR(20),
                    parent_id INTEGER,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (parent_id) REFERENCES item_category(id)
                )
            ''',
            
            'item_wishlist': '''
                CREATE TABLE item_wishlist (
                    id INTEGER PRIMARY KEY AUTO_INCREMENT,
                    user_id INTEGER NOT NULL,
                    item_id INTEGER NOT NULL,
                    priority INTEGER DEFAULT 1,
                    notes TEXT,
                    date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notifications_enabled BOOLEAN DEFAULT TRUE,
                    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
                    FOREIGN KEY (item_id) REFERENCES item(id) ON DELETE CASCADE,
                    UNIQUE KEY unique_user_item (user_id, item_id)
                )
            ''',
            
            'item_review': '''
                CREATE TABLE item_review (
                    id INTEGER PRIMARY KEY AUTO_INCREMENT,
                    item_id INTEGER NOT NULL,
                    borrower_id INTEGER NOT NULL,
                    borrow_request_id INTEGER,
                    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                    review_text TEXT,
                    pros TEXT,
                    cons TEXT,
                    condition_rating INTEGER CHECK (condition_rating >= 1 AND condition_rating <= 5),
                    owner_response TEXT,
                    is_verified BOOLEAN DEFAULT FALSE,
                    helpful_count INTEGER DEFAULT 0,
                    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    date_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (item_id) REFERENCES item(id) ON DELETE CASCADE,
                    FOREIGN KEY (borrower_id) REFERENCES user(id) ON DELETE CASCADE,
                    FOREIGN KEY (borrow_request_id) REFERENCES borrow_request(id) ON DELETE SET NULL
                )
            ''',
            
            'item_message': '''
                CREATE TABLE item_message (
                    id INTEGER PRIMARY KEY AUTO_INCREMENT,
                    item_id INTEGER NOT NULL,
                    sender_id INTEGER NOT NULL,
                    receiver_id INTEGER NOT NULL,
                    borrow_request_id INTEGER,
                    message_text TEXT NOT NULL,
                    message_type VARCHAR(20) DEFAULT 'general',
                    is_read BOOLEAN DEFAULT FALSE,
                    parent_message_id INTEGER,
                    attachments TEXT,
                    date_sent TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (item_id) REFERENCES item(id) ON DELETE CASCADE,
                    FOREIGN KEY (sender_id) REFERENCES user(id) ON DELETE CASCADE,
                    FOREIGN KEY (receiver_id) REFERENCES user(id) ON DELETE CASCADE,
                    FOREIGN KEY (borrow_request_id) REFERENCES borrow_request(id) ON DELETE CASCADE,
                    FOREIGN KEY (parent_message_id) REFERENCES item_message(id) ON DELETE CASCADE
                )
            ''',
            
            'item_report': '''
                CREATE TABLE item_report (
                    id INTEGER PRIMARY KEY AUTO_INCREMENT,
                    item_id INTEGER NOT NULL,
                    reporter_id INTEGER NOT NULL,
                    report_type VARCHAR(50) NOT NULL,
                    reason TEXT NOT NULL,
                    description TEXT,
                    status VARCHAR(20) DEFAULT 'pending',
                    moderator_id INTEGER,
                    moderator_notes TEXT,
                    date_reported TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    date_resolved TIMESTAMP,
                    FOREIGN KEY (item_id) REFERENCES item(id) ON DELETE CASCADE,
                    FOREIGN KEY (reporter_id) REFERENCES user(id) ON DELETE CASCADE,
                    FOREIGN KEY (moderator_id) REFERENCES user(id) ON DELETE SET NULL
                )
            '''
        }
        
        # Create tables that don't exist
        created_tables = []
        for table_name, create_sql in tables_to_create.items():
            if table_name not in existing_tables:
                try:
                    print(f"Creating table: {table_name}")
                    db.session.execute(text(create_sql))
                    created_tables.append(table_name)
                except Exception as e:
                    print(f"Error creating table {table_name}: {e}")
        
        # Update borrow_request table if needed
        if 'borrow_request' in existing_tables:
            try:
                # Add missing columns to borrow_request
                borrow_request_updates = [
                    "ALTER TABLE borrow_request ADD COLUMN priority INTEGER DEFAULT 1",
                    "ALTER TABLE borrow_request ADD COLUMN special_instructions TEXT",
                    "ALTER TABLE borrow_request ADD COLUMN estimated_return_date DATE",
                    "ALTER TABLE borrow_request ADD COLUMN actual_return_date DATE",
                    "ALTER TABLE borrow_request ADD COLUMN return_condition TEXT",
                    "ALTER TABLE borrow_request ADD COLUMN late_fees DECIMAL(10,2) DEFAULT 0.00",
                    "ALTER TABLE borrow_request ADD COLUMN damage_reported BOOLEAN DEFAULT FALSE",
                    "ALTER TABLE borrow_request ADD COLUMN damage_description TEXT",
                    "ALTER TABLE borrow_request ADD COLUMN satisfaction_rating INTEGER",
                    "ALTER TABLE borrow_request ADD COLUMN borrower_notes TEXT",
                    "ALTER TABLE borrow_request ADD COLUMN owner_notes TEXT"
                ]
                
                for update_sql in borrow_request_updates:
                    try:
                        db.session.execute(text(update_sql))
                    except Exception as e:
                        # Column might already exist
                        if "Duplicate column name" not in str(e):
                            print(f"Error updating borrow_request: {e}")
                
                print("Updated borrow_request table")
            except Exception as e:
                print(f"Error updating borrow_request table: {e}")
        
        # Add some default categories
        try:
            default_categories = [
                ('Electronics', 'Electronic devices and gadgets', 'laptop', '#3498db'),
                ('Books & Study', 'Academic books and study materials', 'book', '#e74c3c'),
                ('Sports & Fitness', 'Sports equipment and fitness gear', 'dumbbell', '#2ecc71'),
                ('Tools & Equipment', 'Tools and equipment for various tasks', 'wrench', '#f39c12'),
                ('Home & Living', 'Household items and appliances', 'home', '#9b59b6'),
                ('Transport', 'Vehicles and transportation', 'car', '#34495e'),
                ('Art & Creative', 'Art supplies and creative materials', 'paint-brush', '#e67e22'),
                ('Other', 'Miscellaneous items', 'tag', '#95a5a6')
            ]
            
            for name, desc, icon, color in default_categories:
                try:
                    db.session.execute(text(
                        "INSERT IGNORE INTO item_category (name, description, icon, color) VALUES (%s, %s, %s, %s)"
                    ), (name, desc, icon, color))
                except:
                    pass  # Category might already exist
                    
            print("Added default categories")
        except Exception as e:
            print(f"Error adding default categories: {e}")
        
        # Commit all changes
        db.session.commit()
        print(f"✅ Successfully created {len(created_tables)} new tables: {created_tables}")
        
        # Verify tables
        result = db.session.execute(text("SHOW TABLES"))
        final_tables = {row[0] for row in result}
        print(f"Final tables: {sorted(final_tables)}")
        
        print("🎉 Database tables creation completed!")

if __name__ == "__main__":
    create_new_tables()