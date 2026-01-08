"""
Authentication Utilities for HR Management System
"""

from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user
from app.models import User

def admin_required(f):
    """
    Decorator to require admin role for accessing admin functions
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        
        if not current_user.has_role('admin'):
            flash('Access denied. Administrator privileges required.', 'error')
            return redirect(url_for('dashboard.index'))
        
        return f(*args, **kwargs)
    return decorated_function

def hr_required(f):
    """
    Decorator to require HR role for accessing HR functions
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        
        if not (current_user.has_role('admin') or current_user.has_role('hr')):
            flash('Access denied. HR privileges required.', 'error')
            return redirect(url_for('dashboard.index'))
        
        return f(*args, **kwargs)
    return decorated_function

def requires_first_time_password_change(f):
    """
    Decorator to enforce password change on first login
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated and hasattr(current_user, 'needs_password_change'):
            # If user needs to change password (e.g., first time login or password reset)
            if getattr(current_user, 'needs_password_change', False):
                flash('Please change your password before continuing.', 'warning')
                return redirect(url_for('auth.change_password'))
        
        return f(*args, **kwargs)
    return decorated_function