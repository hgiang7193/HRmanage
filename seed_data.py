"""
Comprehensive Data Seeding Script
=================================

This script creates initial data for the HR Management System including:
- Admin user account
- Default roles (admin, hr, employee, pm)
- Sample departments
- Sample positions
- Sample ranks
"""

import os
import sys
from datetime import datetime, timezone

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, User, Role, Department, Position, Rank

def seed_initial_data():
    """
    Seed the database with initial essential data
    """
    app = create_app()
    
    with app.app_context():
        # Create all tables if they don't exist
        db.create_all()
        print("✅ Database tables created/verified")
        
        # Create default roles if they don't exist
        roles_to_create = [
            {'name': 'admin', 'description': 'Administrator with full system access'},
            {'name': 'hr', 'description': 'Human Resources with HR-specific permissions'},
            {'name': 'employee', 'description': 'Regular employee with limited access'},
            {'name': 'pm', 'description': 'Project Manager with project-specific permissions'},
        ]
        
        for role_data in roles_to_create:
            existing_role = Role.query.filter_by(name=role_data['name']).first()
            if not existing_role:
                role = Role(
                    name=role_data['name'],
                    description=role_data['description'],
                    permissions='{}'  # Will be updated with specific permissions later
                )
                db.session.add(role)
                print(f"📝 Created role: {role_data['name']}")
        
        db.session.commit()
        
        # Update admin role with full permissions
        admin_role = Role.query.filter_by(name='admin').first()
        if admin_role and admin_role.permissions == '{}':
            admin_role.permissions = '{"admin": true, "hr": true, "employee": true, "project": true, "reports": true, "attendance": true, "recruitment": true}'
            db.session.commit()
            print("🔐 Updated admin role with full permissions")
        
        # Create sample departments if none exist
        if Department.query.count() == 0:
            departments = [
                {'name': 'Human Resources', 'code': 'HR', 'description': 'Human Resources Department'},
                {'name': 'Information Technology', 'code': 'IT', 'description': 'Information Technology Department'},
                {'name': 'Finance', 'code': 'FIN', 'description': 'Finance Department'},
                {'name': 'Marketing', 'code': 'MKT', 'description': 'Marketing Department'},
                {'name': 'Sales', 'code': 'SALES', 'description': 'Sales Department'},
            ]
            
            for dept_data in departments:
                dept = Department(
                    name=dept_data['name'],
                    code=dept_data['code'],
                    description=dept_data['description'],
                    status='active'
                )
                db.session.add(dept)
            
            db.session.commit()
            print(f"🏢 Created {len(departments)} sample departments")
        
        # Create sample positions if none exist
        if Position.query.count() == 0:
            positions = [
                {'name': 'CEO', 'description': 'Chief Executive Officer'},
                {'name': 'CTO', 'description': 'Chief Technology Officer'},
                {'name': 'HR Manager', 'description': 'Human Resources Manager'},
                {'name': 'Team Lead', 'description': 'Team Leader/Supervisor'},
                {'name': 'Senior Developer', 'description': 'Senior Software Developer'},
                {'name': 'Developer', 'description': 'Software Developer'},
                {'name': 'Junior Developer', 'description': 'Junior Software Developer'},
                {'name': 'HR Specialist', 'description': 'Human Resources Specialist'},
                {'name': 'Accountant', 'description': 'Financial Accountant'},
                {'name': 'Marketing Specialist', 'description': 'Marketing Specialist'},
            ]
            
            for pos_data in positions:
                pos = Position(
                    name=pos_data['name'],
                    description=pos_data['description'],
                    status='active'
                )
                db.session.add(pos)
            
            db.session.commit()
            print(f"💼 Created {len(positions)} sample positions")
        
        # Create sample ranks if none exist
        if Rank.query.count() == 0:
            ranks = [
                {'name': 'Intern', 'code': 'INT', 'level': 1, 'description': 'Internship Level'},
                {'name': 'Fresher', 'code': 'FRS', 'level': 2, 'description': 'Entry Level'},
                {'name': 'Junior', 'code': 'JUN', 'level': 3, 'description': 'Junior Level'},
                {'name': 'Middle', 'code': 'MID', 'level': 4, 'description': 'Middle Level'},
                {'name': 'Senior', 'code': 'SR', 'level': 5, 'description': 'Senior Level'},
                {'name': 'Lead', 'code': 'LD', 'level': 6, 'description': 'Lead Level'},
                {'name': 'Manager', 'code': 'MG', 'level': 7, 'description': 'Management Level'},
                {'name': 'Director', 'code': 'DIR', 'level': 8, 'description': 'Director Level'},
                {'name': 'VP', 'code': 'VP', 'level': 9, 'description': 'Vice President'},
                {'name': 'Executive', 'code': 'EXEC', 'level': 10, 'description': 'Executive Level'},
            ]
            
            for rank_data in ranks:
                rank = Rank(
                    name=rank_data['name'],
                    code=rank_data['code'],
                    level=rank_data['level'],
                    description=rank_data['description'],
                    status='active'
                )
                db.session.add(rank)
            
            db.session.commit()
            print(f"🎖️  Created {len(ranks)} sample ranks")
        
        # Check if admin user already exists
        admin_user = User.query.filter((User.username == 'admin') | (User.email == 'admin@congty.vn')).first()
        
        if admin_user:
            print(f"✅ Admin account already exists: {admin_user.username}")
        else:
            # Get the admin role
            admin_role = Role.query.filter_by(name='admin').first()
            
            # Create the default admin user
            admin_user = User(
                username='admin',
                email='admin@congty.vn',
                first_name='Quản trị',
                last_name='Hệ thống',
                employee_code='EMP001',
                status='active',
                hire_date=datetime.now(timezone.utc).date(),
                phone='+84-123456789',
                must_change_password=True  # Force password change on first login
            )
            admin_user.set_password('Admin@123')  # Default password
            admin_user.roles.append(admin_role)
            
            db.session.add(admin_user)
            db.session.commit()
            
            print("👤 Created initial admin account")
        
        print("\n🎉 Database seeding completed successfully!")
        print(f"📊 Total records created:")
        print(f"   Roles: {Role.query.count()}")
        print(f"   Departments: {Department.query.count()}")
        print(f"   Positions: {Position.query.count()}")
        print(f"   Ranks: {Rank.query.count()}")
        print(f"   Users: {User.query.count()}")

if __name__ == '__main__':
    print("🌱 Seeding HR Management System with initial data...")
    print("=" * 60)
    
    seed_initial_data()
    
    print("=" * 60)
    print("💡 You can now start the application and log in with the admin account.")
    print("👤 Username: admin")
    print("🔑 Password: Admin@123")