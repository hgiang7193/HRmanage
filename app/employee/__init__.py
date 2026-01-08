from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_required, current_user
from app import db
from app.models import User, Department, Position
from datetime import datetime

bp = Blueprint('employee', __name__)

@bp.route('/')
@login_required
def index():
    # Check if user has permission to view employees
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to view employees', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get filter parameters
    name_filter = request.args.get('name', '')
    department_filter = request.args.get('department', type=int)
    status_filter = request.args.get('status', '')
    gender_filter = request.args.get('gender', '')
    manager_filter = request.args.get('manager', type=int)
    keyword_filter = request.args.get('keyword', '')
    
    # Build query
    employees = User.query
    
    if name_filter:
        employees = employees.filter(User.first_name.contains(name_filter) | User.last_name.contains(name_filter))
    
    if department_filter:
        employees = employees.filter(User.department_id == department_filter)
    
    if status_filter and status_filter != 'all':
        employees = employees.filter(User.status == status_filter)
    
    # Get departments for filter dropdown
    departments = Department.query.all()
    managers = User.query.filter(User.roles.any(name='hr') | User.roles.any(name='admin')).all()
    
    employees = employees.all()
    
    return render_template('employee/list.html', 
                           employees=employees,
                           departments=departments,
                           managers=managers,
                           filters={
                               'name': name_filter,
                               'department': department_filter,
                               'status': status_filter,
                               'gender': gender_filter,
                               'manager': manager_filter,
                               'keyword': keyword_filter
                           })

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    # Check if user has permission to add employees
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to add employees', 'error')
        return redirect(url_for('employee.index'))
    
    if request.method == 'POST':
        # Get form data
        username = request.form['username']
        email = request.form['email']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        employee_code = request.form['employee_code']
        department_id = request.form.get('department_id', type=int)
        position_id = request.form.get('position_id', type=int)

        manager_id = request.form.get('manager_id', type=int)
        hire_date = request.form.get('hire_date')
        password = request.form['password']
        
        # Validate unique constraints
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('employee.add'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return redirect(url_for('employee.add'))
        
        if User.query.filter_by(employee_code=employee_code).first():
            flash('Employee code already exists', 'error')
            return redirect(url_for('employee.add'))
        
        # Create new employee
        employee = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            employee_code=employee_code,
            department_id=department_id,
            position_id=position_id,

            manager_id=manager_id,
            hire_date=hire_date,
            status='active'
        )
        employee.set_password(password)
        
        db.session.add(employee)
        db.session.commit()
        
        flash('Employee added successfully', 'success')
        return redirect(url_for('employee.index'))
    
    # Get options for dropdowns
    departments = Department.query.all()
    positions = Position.query.all()

    managers = User.query.filter(User.roles.any(name='hr') | User.roles.any(name='admin')).all()
    
    return render_template('employee/add.html',
                           departments=departments,
                           positions=positions,
                           managers=managers)

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    # Check if user has permission to edit employees
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to edit employees', 'error')
        return redirect(url_for('dashboard.index'))
    
    employee = User.query.get_or_404(id)
    
    if request.method == 'POST':
        # Get form data
        employee.first_name = request.form['first_name']
        employee.last_name = request.form['last_name']
        employee.email = request.form['email']
        employee.employee_code = request.form['employee_code']
        employee.department_id = request.form.get('department_id', type=int)
        employee.position_id = request.form.get('position_id', type=int)

        employee.manager_id = request.form.get('manager_id', type=int)
        employee.hire_date = request.form.get('hire_date')
        employee.status = request.form.get('status', 'active')
        
        # Check if email or employee code already exists for other users
        existing_user_email = User.query.filter(User.email == employee.email, User.id != id).first()
        existing_user_code = User.query.filter(User.employee_code == employee.employee_code, User.id != id).first()
        
        if existing_user_email:
            flash('Email already exists for another employee', 'error')
            return redirect(url_for('employee.edit', id=id))
        
        if existing_user_code:
            flash('Employee code already exists for another employee', 'error')
            return redirect(url_for('employee.edit', id=id))
        
        db.session.commit()
        flash('Employee updated successfully', 'success')
        return redirect(url_for('employee.index'))
    
    # Get options for dropdowns
    departments = Department.query.all()
    positions = Position.query.all()

    managers = User.query.filter(User.roles.any(name='hr') | User.roles.any(name='admin')).all()
    
    return render_template('employee/edit.html',
                           employee=employee,
                           departments=departments,
                           positions=positions,
                           managers=managers)

@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    # Check if user has permission to delete employees
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to delete employees', 'error')
        return redirect(url_for('employee.index'))
    
    employee = User.query.get_or_404(id)
    
    # Check if employee has project assignments or attendance records
    # (implement logic to prevent deletion if employee has related records)
    
    # For now, let's assume we can delete if no project assignments
    from app.models import ProjectAssignment, Attendance
    project_assignments = ProjectAssignment.query.filter_by(employee_id=id).count()
    attendance_records = Attendance.query.filter_by(employee_id=id).count()
    
    if project_assignments > 0 or attendance_records > 0:
        flash('Cannot delete employee with project assignments or attendance records', 'error')
        return redirect(url_for('employee.index'))
    
    db.session.delete(employee)
    db.session.commit()
    
    flash('Employee deleted successfully', 'success')
    return redirect(url_for('employee.index'))

@bp.route('/export')
@login_required
def export():
    # Check if user has permission to export employees
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to export employees', 'error')
        return redirect(url_for('employee.index'))
    
    # In a real app, this would generate an Excel file
    # For now, just redirect back to employee list
    flash('Export functionality would be implemented here', 'info')
    return redirect(url_for('employee.index'))