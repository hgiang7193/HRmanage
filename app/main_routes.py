from flask import render_template, redirect, url_for, request
from app import db
from app.models import User

def home():
    # If user is authenticated, redirect to dashboard
    from flask_login import current_user
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    else:
        return redirect(url_for('auth.login'))