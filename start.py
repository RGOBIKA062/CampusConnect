#!/usr/bin/env python3
"""
CampusConnect - Application Runner
Run this script to start the CampusConnect application
"""

import os
import sys
from app import create_app, db
from app.models import User

def main():
    """Main function to run the application"""
    
    print("🎓 CampusConnect - Starting Application...")
    print("=" * 50)
    
    # Check if database is initialized
    app = create_app()
    
    with app.app_context():
        try:
            # Try to query a user to see if database is set up
            User.query.first()
            print("✅ Database connection successful!")
        except Exception as e:
            print("❌ Database not initialized!")
            print("Please run: python init_db.py")
            print(f"Error: {str(e)}")
            sys.exit(1)
    
    print("🚀 Starting CampusConnect...")
    print("📱 Access the application at: http://localhost:5000")
    print("🔐 Admin login: username=admin, password=admin123")
    print("=" * 50)
    
    # Run the application
    try:
        app.run(debug=True, 
                host='0.0.0.0', 
                port=5000)
    except KeyboardInterrupt:
        print("\n👋 Thanks for using CampusConnect!")
    except Exception as e:
        print(f"❌ Error starting application: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()