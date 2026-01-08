from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import User, Attendance, LeaveRequest, Worklog, Project
from datetime import datetime, date, timezone
from sqlalchemy import func

bp = Blueprint('dashboard', __name__)

def general_dashboard():
    # Get user's personal information
    user = current_user
    
    # Get today's attendance
    today_attendance = Attendance.query.filter_by(
        employee_id=current_user.id,
        date=date.today()
    ).first()
    
    # Get pending requests
    pending_leaves = LeaveRequest.query.filter_by(
        employee_id=current_user.id,
        status='pending'
    ).count()
    
    pending_worklogs = Worklog.query.filter_by(
        employee_id=current_user.id,
        status='submitted'
    ).count()
    
    # Get upcoming projects
    active_projects = len([pa.project for pa in current_user.project_assignments if pa.status == 'active'])
    
    # For admin/HR, show additional stats
    is_admin = current_user.has_role('admin')
    is_hr = current_user.has_role('hr')
    
    # Calculate attendance stats for pie chart (last month)
    from datetime import timedelta
    import calendar
    
    # Get first and last day of current month
    today = date.today()
    first_day = today.replace(day=1)
    last_day = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    
    monthly_attendance = Attendance.query.filter(
        Attendance.employee_id == current_user.id,
        Attendance.date >= first_day,
        Attendance.date <= last_day
    ).all()
    
    # Count attendance types
    on_time = sum(1 for att in monthly_attendance if att.status == 'on_time')
    late = sum(1 for att in monthly_attendance if att.status == 'late')
    leave = sum(1 for att in monthly_attendance if att.status == 'leave')
    absent = sum(1 for att in monthly_attendance if att.status == 'absent')
    
    # Get recent notifications (last 5)
    recent_notifications = [
        {'message': 'Welcome to the HR Management System', 'date': '2023-01-01'},
        {'message': 'Your leave request has been approved', 'date': '2023-01-02'},
        {'message': 'New project assigned', 'date': '2023-01-03'}
    ]
    
    return render_template('dashboard/index.html', 
                           user=user,
                           today_attendance=today_attendance,
                           pending_leaves=pending_leaves,
                           pending_worklogs=pending_worklogs,
                           active_projects=active_projects,
                           is_admin=is_admin,
                           is_hr=is_hr,
                           attendance_stats={
                               'on_time': on_time,
                               'late': late,
                               'leave': leave,
                               'absent': absent
                           },
                           notifications=recent_notifications)

def admin_dashboard():
    # Admin-specific dashboard with comprehensive statistics
    user = current_user
    
    # Get admin-specific stats
    total_users = User.query.count()
    total_departments = User.query.filter_by(department_id=current_user.department_id).count() if current_user.department_id else 0
    total_projects = Project.query.count()
    
    # Get today's attendance stats for all employees
    today_attendance = Attendance.query.filter_by(
        date=date.today()
    ).all()
    
    present_count = sum(1 for att in today_attendance if att.status in ['on_time', 'late'])
    absent_count = sum(1 for att in today_attendance if att.status == 'absent')
    leave_count = sum(1 for att in today_attendance if att.status == 'leave')
    
    # Pending requests across the system
    pending_leaves = LeaveRequest.query.filter_by(status='pending').count()
    pending_worklogs = Worklog.query.filter_by(status='submitted').count()
    
    # Recent activities
    recent_notifications = [
        {'message': f'New employee joined: {User.query.count()} total', 'date': 'Today'},
        {'message': f'Pending leave requests: {pending_leaves}', 'date': 'Today'},
        {'message': f'Pending worklogs: {pending_worklogs}', 'date': 'Today'}
    ]
    
    return render_template('dashboard/admin_index.html',
                           user=user,
                           total_users=total_users,
                           total_projects=total_projects,
                           present_count=present_count,
                           absent_count=absent_count,
                           leave_count=leave_count,
                           pending_leaves=pending_leaves,
                           pending_worklogs=pending_worklogs,
                           notifications=recent_notifications)

@bp.route('/')
@login_required
def index():
    # Show personalized dashboard based on user role
    # Admin users get redirected to admin dashboard
    if current_user.has_role('admin'):
        return admin_dashboard()
    
    # Regular users get general dashboard
    return general_dashboard()

@bp.route('/admin')
@login_required
def admin_dashboard_route():
    """Explicit route for admin dashboard"""
    if not current_user.has_role('admin'):
        flash('Access denied. Administrator privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    return admin_dashboard()