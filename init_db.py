"""
Database initialization and setup
Run this to create the database tables and initial data
"""

from app import create_app, db
from app.models import *
import os

def init_database():
    """Initialize the database with tables and initial data"""
    app = create_app()
    
    with app.app_context():
        print("🔄 Initializing database...")
        
        # Create all tables
        db.create_all()
        print("📊 Created tables for all models")
        
        # Create initial skills for volunteers
        initial_skills = [
            {'name': 'Event Management', 'category': 'Organization', 'description': 'Planning and organizing events'},
            {'name': 'Public Speaking', 'category': 'Communication', 'description': 'Speaking in front of groups'},
            {'name': 'Teaching/Tutoring', 'category': 'Education', 'description': 'Teaching and mentoring students'},
            {'name': 'Technology Support', 'category': 'Technical', 'description': 'Helping with computers and technology'},
            {'name': 'Social Media Management', 'category': 'Marketing', 'description': 'Managing social media accounts'},
            {'name': 'Fundraising', 'category': 'Finance', 'description': 'Raising funds for causes'},
            {'name': 'Community Outreach', 'category': 'Social', 'description': 'Connecting with community members'},
            {'name': 'Administrative Support', 'category': 'Organization', 'description': 'General administrative tasks'},
            {'name': 'Creative Design', 'category': 'Creative', 'description': 'Graphic design and creative work'},
            {'name': 'Sports Coordination', 'category': 'Sports', 'description': 'Organizing sports activities'}
        ]
        
        skills_added = 0
        for skill_data in initial_skills:
            if not Skill.query.filter_by(name=skill_data['name']).first():
                skill = Skill(**skill_data)
                db.session.add(skill)
                skills_added += 1
        
        try:
            db.session.commit()
            print("✅ Database initialized successfully!")
            print(f"🎯 Added {skills_added} initial skills")
            print("\n🚀 You can now run the application!")
            print("💡 Create your first user by registering through the application")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error initializing database: {str(e)}")
            raise

if __name__ == '__main__':
    init_database()