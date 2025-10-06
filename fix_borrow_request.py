import os, sys
sys.path.append('.')
from app import create_app
from app.models import db
from sqlalchemy import text

app = create_app()
with app.app_context():
    print('🔧 Updating borrow_request table schema...')
    
    # Add missing columns one by one
    columns = [
        ('purpose', 'TEXT'),
        ('urgency_level', 'VARCHAR(20) DEFAULT "normal"'),
        ('pickup_method', 'VARCHAR(50) DEFAULT "campus_pickup"'),
        ('meetup_location', 'VARCHAR(255)'),
        ('agreement_accepted', 'BOOLEAN DEFAULT FALSE'),
        ('preferred_pickup_date', 'DATE'),
        ('approved_date', 'TIMESTAMP NULL'),
        ('pickup_date', 'TIMESTAMP NULL'),
        ('expected_return_date', 'DATE'),
        ('deposit_paid', 'DECIMAL(10,2) DEFAULT 0.00'),
        ('late_fee', 'DECIMAL(10,2) DEFAULT 0.00'),
        ('damage_fee', 'DECIMAL(10,2) DEFAULT 0.00'),
        ('rejection_reason', 'TEXT')
    ]
    
    for col_name, col_def in columns:
        try:
            sql = f'ALTER TABLE borrow_request ADD COLUMN {col_name} {col_def}'
            db.session.execute(text(sql))
            print(f'✓ Added column: {col_name}')
        except Exception as e:
            if 'Duplicate column name' not in str(e):
                print(f'✗ Error adding {col_name}: {e}')
    
    db.session.commit()
    print('✅ borrow_request table updated successfully!')