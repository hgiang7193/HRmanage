"""
MySQL Database Initialization Script
===================================

This script creates the initial database schema for the HR Management System using MySQL.
It creates all necessary tables with proper relationships and constraints.
"""

import os
import sys
from datetime import datetime

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, User, Role

def init_mysql_database():
    """
    Initialize the MySQL database with tables and initial admin account
    """
    app = create_app('development')  # Use development config which has MySQL settings
    
    with app.app_context():
        try:
            # Create all tables
            print("Creating database tables...")
            db.create_all()
            print("✅ Database tables created successfully!")
            
            # Check if admin user already exists
            admin_user = User.query.filter((User.username == 'admin') | (User.email == 'admin@congty.vn')).first()
            
            if admin_user:
                print(f"⚠️  Admin account already exists: {admin_user.username} ({admin_user.email})")
                return False
            
            # Check if Admin role exists, if not create it
            admin_role = Role.query.filter_by(name='admin').first()
            if not admin_role:
                admin_role = Role(
                    name='admin',
                    description='Administrator with full system access',
                    permissions='{"admin": true, "hr": true, "employee": true, "project": true, "reports": true, "attendance": true, "recruitment": true}'
                )
                db.session.add(admin_role)
                db.session.commit()
                print("📝 Created 'admin' role")
            
            # Create the default admin user with forced password change
            admin_user = User(
                username='admin',
                email='admin@congty.vn',
                first_name='Quản trị',
                last_name='Hệ thống',
                employee_code='EMP001',
                status='active',
                hire_date=datetime.utcnow().date(),
                phone='+84-123456789',
                must_change_password=True  # Force password change on first login
            )
            # Set password without triggering the automatic reset of must_change_password
            from werkzeug.security import generate_password_hash
            admin_user.password_hash = generate_password_hash('Admin@123')
            admin_user.password_changed_at = datetime.utcnow()
            admin_user.roles.append(admin_role)
            
            db.session.add(admin_user)
            db.session.commit()
            
            print("✅ Initial admin account created successfully!")
            print(f"👤 Username: {admin_user.username}")
            print(f"📧 Email: {admin_user.email}")
            print(f"🔑 Default Password: Admin@123")
            print(f"🆔 Employee Code: {admin_user.employee_code}")
            print("⚠️  SECURITY NOTICE: Please change the default password after first login!")
            
            return True
            
        except Exception as e:
            print(f"❌ Error initializing database: {str(e)}")
            print("💡 Make sure MySQL server is running and credentials are correct.")
            print("💡 Check your config.py file for correct MySQL connection settings.")
            return False

if __name__ == '__main__':
    print("🚀 Initializing HR Management System Database (MySQL)...")
    print("=" * 60)
    
    success = init_mysql_database()
    
    if success:
        print("\n🎉 MySQL database initialization completed successfully!")
        print("📋 You can now start the application and log in with the admin account.")
        print("\n💡 TIP: After first login, go to profile settings and change the default password.")
    else:
        print("\n⚠️  Database initialization failed or was skipped.")
        print("💡 Check the error messages above for troubleshooting information.")
    
    print("=" * 60)