"""
Database initialization and setup script
Run this to create the database tables and initial data
"""

from app import create_app, db
from app.models import *
import os

def init_database():
    """Initialize the database with tables and initial data"""
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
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
        
        for skill_data in initial_skills:
            if not Skill.query.filter_by(name=skill_data['name']).first():
                skill = Skill(**skill_data)
                db.session.add(skill)
        
        # Create sample admin user
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@campusconnect.com',
                first_name='Campus',
                last_name='Administrator',
                student_id='CCADMIN001',
                course='Computer Science',
                year_of_study=4,
                department='Computer Science & Engineering',
                is_hosteller=False,
                is_verified=True,
                reputation_score=5.0
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
        
        try:
            db.session.commit()
            print("✅ Database initialized successfully!")
            print("📊 Created tables for all models")
            print("🎯 Added initial skills and admin user")
            print("\n🔐 Admin Login Credentials:")
            print("   Username: admin")
            print("   Password: admin123")
            print("\n🚀 You can now run the application!")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error initializing database: {str(e)}")

if __name__ == '__main__':
    init_database()