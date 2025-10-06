import sqlite3
import os

db_path = os.path.join('instance', 'campusconnect.db')
print(f'Database exists: {os.path.exists(db_path)}')

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f'Tables: {[t[0] for t in tables]}')
    
    # Check item_rating table (the one that actually exists)
    if ('item_rating',) in tables:
        cursor.execute('PRAGMA table_info(item_rating)')
        columns = cursor.fetchall()
        print('item_rating columns:')
        for col in columns:
            print(f'  {col[1]} ({col[2]})')
    else:
        print('item_rating table not found')
    
    # Also check if item_review exists (it doesn't)
    if ('item_review',) in tables:
        print('item_review table exists')
    else:
        print('item_review table does not exist - this is the problem!')
    
    conn.close()
else:
    print('Database file not found')