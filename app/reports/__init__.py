from flask import Blueprint, render_template, redirect, url_for, request, flash, send_file
from flask_login import login_required, current_user
from app import db
from app.models import User, Department, Attendance, LeaveRequest, Project, Worklog
from datetime import datetime, date
from sqlalchemy import func
import io
import csv
from datetime import datetime

bp = Blueprint('reports', __name__)

# HR Reports
@bp.route('/hr')
@login_required
def hr_reports():
    # Check if user has permission to view HR reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    return render_template('reports/hr_reports/index.html')

@bp.route('/hr/employees')
@login_required
def hr_employees_report():
    # Check if user has permission to view HR reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get filter parameters
    department_filter = request.args.get('department', type=int)
    rank_filter = request.args.get('rank', type=int)
    status_filter = request.args.get('status', '')
    
    # Build query based on user permissions
    employees = User.query
    
    if not current_user.has_role('admin'):
        # Non-admin users only see employees in their department or subordinates
        if current_user.department_id:
            employees = employees.filter(
                (User.department_id == current_user.department_id) |
                (User.manager_id == current_user.id)
            )
    
    if department_filter:
        employees = employees.filter(User.department_id == department_filter)
    
    if rank_filter:
        employees = employees.filter(User.rank_id == rank_filter)
    
    if status_filter and status_filter != 'all':
        employees = employees.filter(User.status == status_filter)
    
    employees = employees.all()
    
    # Get options for filters
    departments = Department.query.all()
    from app.models import Rank
    ranks = Rank.query.all()
    
    return render_template('reports/hr_reports/employees.html',
                           employees=employees,
                           departments=departments,
                           ranks=ranks,
                           filters={
                               'department': department_filter,
                               'rank': rank_filter,
                               'status': status_filter
                           })

@bp.route('/hr/leavers')
@login_required
def hr_leavers_report():
    # Check if user has permission to view HR reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get employees with status 'inactive' (resigned employees)
    leavers = User.query.filter_by(status='inactive').all()
    
    return render_template('reports/hr_reports/leavers.html', leavers=leavers)

# Attendance Reports
@bp.route('/attendance')
@login_required
def attendance_reports():
    # Check if user has permission to view attendance reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    return render_template('reports/attendance_reports/index.html')

@bp.route('/attendance/monthly')
@login_required
def attendance_monthly_report():
    # Check if user has permission to view attendance reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get filter parameters
    department_filter = request.args.get('department', type=int)
    month_filter = request.args.get('month', type=int)  # 1-12
    year_filter = request.args.get('year', type=int)    # e.g., 2023
    
    # Default to current month and year if not provided
    if not month_filter:
        month_filter = date.today().month
    if not year_filter:
        year_filter = date.today().year
    
    # Build query based on user permissions
    attendances = Attendance.query
    
    # Join with users to apply department filtering
    attendances = attendances.join(Attendance.employee)
    
    if not current_user.has_role('admin'):
        # Non-admin users only see attendance for their department
        if current_user.department_id:
            attendances = attendances.filter(User.department_id == current_user.department_id)
    
    if department_filter:
        attendances = attendances.filter(User.department_id == department_filter)
    
    # Filter by month and year
    from sqlalchemy import extract
    attendances = attendances.filter(
        extract('month', Attendance.date) == month_filter,
        extract('year', Attendance.date) == year_filter
    )
    
    attendances = attendances.all()
    
    # Calculate summary statistics
    total_days = len(set([att.date for att in attendances]))
    on_time_count = sum(1 for att in attendances if att.status == 'on_time')
    late_count = sum(1 for att in attendances if att.status == 'late')
    absent_count = sum(1 for att in attendances if att.status == 'absent')
    leave_count = sum(1 for att in attendances if att.status == 'leave')
    
    # Get departments for filter
    departments = Department.query.all()
    
    return render_template('reports/attendance_reports/monthly.html',
                           attendances=attendances,
                           total_days=total_days,
                           on_time_count=on_time_count,
                           late_count=late_count,
                           absent_count=absent_count,
                           leave_count=leave_count,
                           departments=departments,
                           filters={
                               'department': department_filter,
                               'month': month_filter,
                               'year': year_filter
                           })

@bp.route('/attendance/late')
@login_required
def attendance_late_report():
    # Check if user has permission to view attendance reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get late attendance records
    late_attendances = Attendance.query.filter_by(status='late').join(Attendance.employee).all()
    
    return render_template('reports/attendance_reports/late.html', late_attendances=late_attendances)

# Project Reports
@bp.route('/project')
@login_required
def project_reports():
    # Check if user has permission to view project reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    return render_template('reports/project_reports/index.html')

@bp.route('/project/progress')
@login_required
def project_progress_report():
    # Check if user has permission to view project reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get all projects
    projects = Project.query.all()
    
    # Calculate progress for each project (simplified calculation)
    for project in projects:
        # In a real app, this would be a more complex calculation
        # For now, we'll calculate based on time passed
        from datetime import date
        total_days = (project.end_date - project.start_date).days
        if total_days <= 0:
            project.progress = 100 if date.today() >= project.end_date else 0
        else:
            days_passed = (date.today() - project.start_date).days
            project.progress = min(100, max(0, int((days_passed / total_days) * 100)))
    
    return render_template('reports/project_reports/progress.html', projects=projects)

@bp.route('/project/staffing')
@login_required
def project_staffing_report():
    # Check if user has permission to view project reports
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to view reports', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get all projects with their assignments
    from app.models import ProjectAssignment
    projects = Project.query.all()
    
    # Get assignments for each project
    for project in projects:
        project.assignments = ProjectAssignment.query.filter_by(project_id=project.id).join(ProjectAssignment.employee).all()
    
    return render_template('reports/project_reports/staffing.html', projects=projects)

# Export functions
@bp.route('/export/employees')
@login_required
def export_employees():
    # Check if user has permission to export data
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to export data', 'error')
        return redirect(url_for('reports.hr_reports'))
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['ID', 'Employee Code', 'First Name', 'Last Name', 'Email', 'Department', 'Position', 'Rank', 'Hire Date', 'Status'])
    
    # Get employees based on permissions
    employees = User.query
    
    if not current_user.has_role('admin'):
        # Non-admin users only see employees in their department
        if current_user.department_id:
            employees = employees.filter(User.department_id == current_user.department_id)
    
    employees = employees.all()
    
    # Write data rows
    for emp in employees:
        writer.writerow([
            emp.id,
            emp.employee_code,
            emp.first_name,
            emp.last_name,
            emp.email,
            emp.department.name if emp.department else '',
            emp.position.name if emp.position else '',
            emp.rank.name if emp.rank else '',
            emp.hire_date.strftime('%Y-%m-%d') if emp.hire_date else '',
            emp.status
        ])
    
    # Convert to bytes
    output.seek(0)
    import csv
    from flask import Response
    
    # Create response with CSV data
    response = Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=employees_report.csv'}
    )
    
    return response

@bp.route('/export/attendance')
@login_required
def export_attendance():
    # Check if user has permission to export data
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to export data', 'error')
        return redirect(url_for('reports.attendance_reports'))
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Date', 'Employee Code', 'Employee Name', 'Check In', 'Check Out', 'Status'])
    
    # Get attendance records based on permissions
    attendances = Attendance.query.join(Attendance.employee)
    
    if not current_user.has_role('admin'):
        # Non-admin users only see attendance for their department
        if current_user.department_id:
            attendances = attendances.filter(User.department_id == current_user.department_id)
    
    attendances = attendances.all()
    
    # Write data rows
    for att in attendances:
        writer.writerow([
            att.date.strftime('%Y-%m-%d'),
            att.employee.employee_code,
            f"{att.employee.first_name} {att.employee.last_name}",
            att.check_in.strftime('%H:%M:%S') if att.check_in else '',
            att.check_out.strftime('%H:%M:%S') if att.check_out else '',
            att.status
        ])
    
    # Convert to bytes
    output.seek(0)
    
    # Create response with CSV data
    response = Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=attendance_report.csv'}
    )
    
    return response

@bp.route('/export/projects')
@login_required
def export_projects():
    # Check if user has permission to export data
    if not (current_user.has_role('admin') or current_user.has_role('hr') or current_user.has_role('pm')):
        flash('You do not have permission to export data', 'error')
        return redirect(url_for('reports.project_reports'))
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Project Code', 'Project Name', 'Description', 'Start Date', 'End Date', 'Status', 'Project Manager', 'Type'])
    
    # Get projects based on permissions
    projects = Project.query
    
    if not current_user.has_role('admin'):
        # Non-admin users only see projects they manage
        projects = projects.filter(Project.project_manager_id == current_user.id)
    
    projects = projects.all()
    
    # Write data rows
    for proj in projects:
        writer.writerow([
            proj.code,
            proj.name,
            proj.description,
            proj.start_date.strftime('%Y-%m-%d') if proj.start_date else '',
            proj.end_date.strftime('%Y-%m-%d') if proj.end_date else '',
            proj.status,
            f"{proj.project_manager.first_name} {proj.project_manager.last_name}" if proj.project_manager else '',
            proj.project_type
        ])
    
    # Convert to bytes
    output.seek(0)
    
    # Create response with CSV data
    response = Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=projects_report.csv'}
    )
    
    return response