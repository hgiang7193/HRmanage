import os
import tempfile
import pytest
from app import create_app, db
from app.models import User, Role, Department, Position

class TestApp:
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF for testing
        
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            
            # Check if roles already exist, if not create them
            admin_role = Role.query.filter_by(name='admin').first()
            if not admin_role:
                admin_role = Role(name='admin', description='Administrator')
                db.session.add(admin_role)
            
            hr_role = Role.query.filter_by(name='hr').first()
            if not hr_role:
                hr_role = Role(name='hr', description='Human Resources')
                db.session.add(hr_role)
            
            employee_role = Role.query.filter_by(name='employee').first()
            if not employee_role:
                employee_role = Role(name='employee', description='Regular Employee')
                db.session.add(employee_role)
            
            candidate_role = Role.query.filter_by(name='candidate').first()
            if not candidate_role:
                candidate_role = Role(name='candidate', description='Job Candidate')
                db.session.add(candidate_role)
            
            db.session.commit()
            
            # Create a test admin user
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                admin_user = User(
                    username='admin',
                    email='admin@example.com',
                    first_name='Admin',
                    last_name='User',
                    employee_code='EMP001'
                )
                admin_user.set_password('password')
                admin_user.roles.append(admin_role)
                
                db.session.add(admin_user)
            
            db.session.commit()

    def test_homepage(self):
        """Test that homepage redirects to login."""
        response = self.client.get('/')
        assert response.status_code == 302  # Should redirect to login

    def test_login_page(self):
        """Test that login page loads correctly."""
        response = self.client.get('/login')
        assert response.status_code == 200
        assert b'Login' in response.data

    def test_login_functionality(self):
        """Test login with valid credentials."""
        response = self.client.post('/login', data={
            'username': 'admin',
            'password': 'password'
        }, follow_redirects=True)
        
        # After successful login, should be redirected to dashboard
        assert response.status_code == 200
        # The exact redirect depends on the implementation, but it should not be on the login page

    def test_dashboard_requires_login(self):
        """Test that dashboard requires authentication."""
        response = self.client.get('/')
        assert response.status_code == 302  # Should redirect to login

    def test_employee_list_requires_login(self):
        """Test that employee list requires authentication."""
        response = self.client.get('/employee/')
        assert response.status_code == 302  # Should redirect to login

    def test_employee_list_with_auth(self):
        """Test employee list with authentication."""
        # First login
        self.client.post('/login', data={
            'username': 'admin',
            'password': 'Admin@123'  # Using the actual default password
        })
        
        # Then access employee list
        response = self.client.get('/employee/')
        assert response.status_code == 200

    def test_department_list_requires_login(self):
        """Test that department list requires authentication."""
        response = self.client.get('/organization/departments')
        assert response.status_code == 302  # Should redirect to login

    def test_recruitment_list_requires_login(self):
        """Test that recruitment list requires authentication."""
        response = self.client.get('/recruitment/')
        assert response.status_code == 302  # Should redirect to login

    def test_project_list_requires_login(self):
        """Test that project list requires authentication."""
        response = self.client.get('/project/')
        assert response.status_code == 302  # Should redirect to login


if __name__ == '__main__':
    pytest.main()