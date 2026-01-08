from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Department, Position, Shift, User

bp = Blueprint('organization', __name__)

# Department routes
@bp.route('/departments')
@login_required
def departments():
    # Check if user has permission to view departments
    if not current_user.has_role('admin'):
        flash('You do not have permission to view departments', 'error')
        return redirect(url_for('dashboard.index'))
    
    departments = Department.query.all()
    return render_template('organization/departments/list.html', departments=departments)

@bp.route('/departments/add', methods=['GET', 'POST'])
@login_required
def add_department():
    # Check if user has permission to add departments
    if not current_user.has_role('admin'):
        flash('You do not have permission to add departments', 'error')
        return redirect(url_for('organization.departments'))
    
    if request.method == 'POST':
        name = request.form['name']
        code = request.form['code']
        description = request.form['description']
        parent_id = request.form.get('parent_id', type=int)
        manager_id = request.form.get('manager_id', type=int)
        
        # Check if department with same name or code already exists
        if Department.query.filter_by(name=name).first():
            flash('Department with this name already exists', 'error')
            return redirect(url_for('organization.add_department'))
        
        if Department.query.filter_by(code=code).first():
            flash('Department with this code already exists', 'error')
            return redirect(url_for('organization.add_department'))
        
        department = Department(
            name=name,
            code=code,
            description=description,
            parent_id=parent_id,
            manager_id=manager_id,
            status='active'
        )
        
        db.session.add(department)
        db.session.commit()
        
        flash('Department added successfully', 'success')
        return redirect(url_for('organization.departments'))
    
    # Get options for dropdowns
    parent_departments = Department.query.all()
    managers = User.query.filter(User.roles.any(name='hr') | User.roles.any(name='admin')).all()
    
    return render_template('organization/departments/add.html',
                           parent_departments=parent_departments,
                           managers=managers)

@bp.route('/departments/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_department(id):
    # Check if user has permission to edit departments
    if not current_user.has_role('admin'):
        flash('You do not have permission to edit departments', 'error')
        return redirect(url_for('organization.departments'))
    
    department = Department.query.get_or_404(id)
    
    if request.method == 'POST':
        # Check if name or code already exists for another department
        existing_dept_name = Department.query.filter(Department.name == request.form['name'], Department.id != id).first()
        existing_dept_code = Department.query.filter(Department.code == request.form['code'], Department.id != id).first()
        
        if existing_dept_name:
            flash('Department with this name already exists', 'error')
            return redirect(url_for('organization.edit_department', id=id))
        
        if existing_dept_code:
            flash('Department with this code already exists', 'error')
            return redirect(url_for('organization.edit_department', id=id))
        
        department.name = request.form['name']
        department.code = request.form['code']
        department.description = request.form['description']
        department.parent_id = request.form.get('parent_id', type=int)
        department.manager_id = request.form.get('manager_id', type=int)
        department.status = request.form.get('status', 'active')
        
        db.session.commit()
        flash('Department updated successfully', 'success')
        return redirect(url_for('organization.departments'))
    
    # Get options for dropdowns
    parent_departments = Department.query.filter(Department.id != id).all()
    managers = User.query.filter(User.roles.any(name='hr') | User.roles.any(name='admin')).all()
    
    return render_template('organization/departments/edit.html',
                           department=department,
                           parent_departments=parent_departments,
                           managers=managers)

@bp.route('/departments/delete/<int:id>')
@login_required
def delete_department(id):
    # Check if user has permission to delete departments
    if not current_user.has_role('admin'):
        flash('You do not have permission to delete departments', 'error')
        return redirect(url_for('organization.departments'))
    
    department = Department.query.get_or_404(id)
    
    # Check if department has employees
    if department.employees:
        flash('Cannot delete department with employees assigned to it', 'error')
        return redirect(url_for('organization.departments'))
    
    db.session.delete(department)
    db.session.commit()
    
    flash('Department deleted successfully', 'success')
    return redirect(url_for('organization.departments'))

# Position routes
@bp.route('/positions')
@login_required
def positions():
    # Check if user has permission to view positions
    if not current_user.has_role('admin'):
        flash('You do not have permission to view positions', 'error')
        return redirect(url_for('dashboard.index'))
    
    positions = Position.query.all()
    return render_template('organization/positions/list.html', positions=positions)

@bp.route('/positions/add', methods=['GET', 'POST'])
@login_required
def add_position():
    # Check if user has permission to add positions
    if not current_user.has_role('admin'):
        flash('You do not have permission to add positions', 'error')
        return redirect(url_for('organization.positions'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        # Check if position with same name already exists
        if Position.query.filter_by(name=name).first():
            flash('Position with this name already exists', 'error')
            return redirect(url_for('organization.add_position'))
        
        position = Position(
            name=name,
            description=description,
            status='active'
        )
        
        db.session.add(position)
        db.session.commit()
        
        flash('Position added successfully', 'success')
        return redirect(url_for('organization.positions'))
    
    return render_template('organization/positions/add.html')

@bp.route('/positions/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_position(id):
    # Check if user has permission to edit positions
    if not current_user.has_role('admin'):
        flash('You do not have permission to edit positions', 'error')
        return redirect(url_for('organization.positions'))
    
    position = Position.query.get_or_404(id)
    
    if request.method == 'POST':
        # Check if name already exists for another position
        existing_pos = Position.query.filter(Position.name == request.form['name'], Position.id != id).first()
        
        if existing_pos:
            flash('Position with this name already exists', 'error')
            return redirect(url_for('organization.edit_position', id=id))
        
        position.name = request.form['name']
        position.description = request.form['description']
        position.status = request.form.get('status', 'active')
        
        db.session.commit()
        flash('Position updated successfully', 'success')
        return redirect(url_for('organization.positions'))
    
    return render_template('organization/positions/edit.html', position=position)

@bp.route('/positions/delete/<int:id>')
@login_required
def delete_position(id):
    # Check if user has permission to delete positions
    if not current_user.has_role('admin'):
        flash('You do not have permission to delete positions', 'error')
        return redirect(url_for('organization.positions'))
    
    position = Position.query.get_or_404(id)
    
    # Check if position has employees
    if position.employees:
        flash('Cannot delete position with employees assigned to it', 'error')
        return redirect(url_for('organization.positions'))
    
    db.session.delete(position)
    db.session.commit()
    
    flash('Position deleted successfully', 'success')
    return redirect(url_for('organization.positions'))



# Shift routes
@bp.route('/shifts')
@login_required
def shifts():
    # Check if user has permission to view shifts
    if not current_user.has_role('admin'):
        flash('You do not have permission to view shifts', 'error')
        return redirect(url_for('dashboard.index'))
    
    shifts = Shift.query.all()
    return render_template('organization/shifts/list.html', shifts=shifts)

@bp.route('/shifts/add', methods=['GET', 'POST'])
@login_required
def add_shift():
    # Check if user has permission to add shifts
    if not current_user.has_role('admin'):
        flash('You do not have permission to add shifts', 'error')
        return redirect(url_for('organization.shifts'))
    
    if request.method == 'POST':
        name = request.form['name']
        start_time = request.form['start_time']
        end_time = request.form['end_time']
        description = request.form['description']
        
        # Check if shift with same name already exists
        if Shift.query.filter_by(name=name).first():
            flash('Shift with this name already exists', 'error')
            return redirect(url_for('organization.add_shift'))
        
        from datetime import datetime
        # Parse time strings to time objects
        start_time_obj = datetime.strptime(start_time, '%H:%M').time()
        end_time_obj = datetime.strptime(end_time, '%H:%M').time()
        
        shift = Shift(
            name=name,
            start_time=start_time_obj,
            end_time=end_time_obj,
            description=description,
            status='active'
        )
        
        db.session.add(shift)
        db.session.commit()
        
        flash('Shift added successfully', 'success')
        return redirect(url_for('organization.shifts'))
    
    return render_template('organization/shifts/add.html')

@bp.route('/shifts/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_shift(id):
    # Check if user has permission to edit shifts
    if not current_user.has_role('admin'):
        flash('You do not have permission to edit shifts', 'error')
        return redirect(url_for('organization.shifts'))
    
    shift = Shift.query.get_or_404(id)
    
    if request.method == 'POST':
        # Check if name already exists for another shift
        existing_shift = Shift.query.filter(Shift.name == request.form['name'], Shift.id != id).first()
        
        if existing_shift:
            flash('Shift with this name already exists', 'error')
            return redirect(url_for('organization.edit_shift', id=id))
        
        from datetime import datetime
        start_time = request.form['start_time']
        end_time = request.form['end_time']
        
        shift.name = request.form['name']
        shift.start_time = datetime.strptime(start_time, '%H:%M').time()
        shift.end_time = datetime.strptime(end_time, '%H:%M').time()
        shift.description = request.form['description']
        shift.status = request.form.get('status', 'active')
        
        db.session.commit()
        flash('Shift updated successfully', 'success')
        return redirect(url_for('organization.shifts'))
    
    return render_template('organization/shifts/edit.html', shift=shift)

@bp.route('/shifts/delete/<int:id>')
@login_required
def delete_shift(id):
    # Check if user has permission to delete shifts
    if not current_user.has_role('admin'):
        flash('You do not have permission to delete shifts', 'error')
        return redirect(url_for('organization.shifts'))
    
    shift = Shift.query.get_or_404(id)
    
    db.session.delete(shift)
    db.session.commit()
    
    flash('Shift deleted successfully', 'success')
    return redirect(url_for('organization.shifts'))