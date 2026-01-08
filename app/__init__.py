from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
import os

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()

def create_app(config_name='default'):
    from config import config
    import os
    # Set the template and static folders relative to the project root, not the 'app' package
    app = Flask(__name__,
                template_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates'),
                static_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static'))
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Configuration will be loaded from config file
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    # Register blueprints
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='')
    
    from app.dashboard import bp as dashboard_bp
    app.register_blueprint(dashboard_bp, url_prefix='')
    
    from app.employee import bp as employee_bp
    app.register_blueprint(employee_bp, url_prefix='/employee')
    
    from app.organization import bp as organization_bp
    app.register_blueprint(organization_bp, url_prefix='/organization')
    
    from app.project import bp as project_bp
    app.register_blueprint(project_bp, url_prefix='/project')
    
    from app.attendance import bp as attendance_bp
    app.register_blueprint(attendance_bp, url_prefix='/attendance')
    
    from app.reports import bp as reports_bp
    app.register_blueprint(reports_bp, url_prefix='/reports')
    
    from app.roles import bp as roles_bp
    app.register_blueprint(roles_bp, url_prefix='/roles')
    
    from app.recruitment import bp as recruitment_bp
    app.register_blueprint(recruitment_bp, url_prefix='/recruitment')
    
    # Register main routes
    from app import main_routes
    app.add_url_rule('/', 'index', main_routes.home)
    
    return app