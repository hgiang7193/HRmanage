"""
Initial Admin Account Seed Script
===============================

This script creates the initial admin account when the system is deployed for the first time.
It ensures that there is at least one admin user to manage the system.
"""

import os
import sys
from datetime import datetime

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, User, Role
from werkzeug.security import generate_password_hash

def create_admin_account(username='admin', password='Admin@123', email='admin@congty.vn', 
                        first_name='Quản trị', last_name='Hệ thống', employee_code='EMP001'):
    """
    Creates an initial admin account if it doesn't already exist
    """
    app = create_app()
    
    with app.app_context():
        # Check if admin user already exists
        existing_admin = User.query.filter_by(username=username).first()
        if existing_admin:
            print(f"⚠️  Admin user '{username}' already exists. Skipping creation.")
            return False
        
        # Check if Admin role exists, if not create it
        admin_role = Role.query.filter_by(name='admin').first()
        if not admin_role:
            admin_role = Role(
                name='admin',
                description='Administrator with full system access',
                permissions='{"admin": true, "hr": true, "employee": true, "project": true, "reports": true}'
            )
            db.session.add(admin_role)
            db.session.commit()
            print("📝 Created 'admin' role")
        
        # Create the admin user
        admin_user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            employee_code=employee_code,
            status='active',
            hire_date=datetime.utcnow().date()
        )
        admin_user.set_password(password)
        admin_user.roles.append(admin_role)
        
        db.session.add(admin_user)
        db.session.commit()
        
        print(f"✅ Initial admin account created successfully!")
        print(f"👤 Username: {username}")
        print(f"📧 Email: {email}")
        print(f"🔑 Password: {password} (Please change on first login)")
        print(f"⚠️  Security Note: Please require password change on first login")
        
        return True

def main():
    """
    Main function to run the seed script
    """
    print("🚀 Running Initial Admin Account Seed Script...")
    print("-" * 50)
    
    # Get parameters from command line or use defaults
    import argparse
    
    parser = argparse.ArgumentParser(description='Create initial admin account for HR Management System')
    parser.add_argument('--username', default='admin', help='Admin username (default: admin)')
    parser.add_argument('--password', default='Admin@123', help='Admin password (default: Admin@123)')
    parser.add_argument('--email', default='admin@congty.vn', help='Admin email (default: admin@congty.vn)')
    parser.add_argument('--first-name', dest='first_name', default='Quản trị', help='Admin first name (default: Quản trị)')
    parser.add_argument('--last-name', dest='last_name', default='Hệ thống', help='Admin last name (default: Hệ thống)')
    parser.add_argument('--employee-code', dest='employee_code', default='EMP001', help='Admin employee code (default: EMP001)')
    
    args = parser.parse_args()
    
    success = create_admin_account(
        username=args.username,
        password=args.password,
        email=args.email,
        first_name=args.first_name,
        last_name=args.last_name,
        employee_code=args.employee_code
    )
    
    if success:
        print("\n🎉 Initial admin account setup completed successfully!")
        print("📋 Next steps:")
        print("   1. Log in to the system using the credentials above")
        print("   2. Change the default password immediately")
        print("   3. Configure additional users and roles as needed")
    else:
        print("\n⚠️  Script completed, but no changes were made (admin account already exists)")

if __name__ == '__main__':
    main()