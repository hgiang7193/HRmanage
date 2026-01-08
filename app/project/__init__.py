from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Project, User, ProjectAssignment
from datetime import datetime

bp = Blueprint('project', __name__)

@bp.route('/')
@login_required
def index():
    # Check if user has permission to view projects
    if not (current_user.has_role('admin') or current_user.has_role('hr') or 
            current_user.has_role('accounting') or current_user.has_role('pm')):
        flash('You do not have permission to view projects', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get filter parameters
    status_filter = request.args.get('status', '')
    project_type_filter = request.args.get('project_type', '')
    pm_filter = request.args.get('pm', type=int)
    
    # Build query
    projects = Project.query
    
    if status_filter and status_filter != 'all':
        projects = projects.filter(Project.status == status_filter)
    
    if project_type_filter and project_type_filter != 'all':
        projects = projects.filter(Project.project_type == project_type_filter)
    
    if pm_filter:
        projects = projects.filter(Project.project_manager_id == pm_filter)
    
    projects = projects.all()
    
    # Get project managers for filter dropdown
    project_managers = User.query.filter(User.roles.any(name='pm') | User.roles.any(name='admin')).all()
    
    return render_template('project/list.html', 
                           projects=projects,
                           project_managers=project_managers,
                           filters={
                               'status': status_filter,
                               'project_type': project_type_filter,
                               'pm': pm_filter
                           })

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    # Check if user has permission to add projects
    if not (current_user.has_role('admin') or current_user.has_role('pm')):
        flash('You do not have permission to add projects', 'error')
        return redirect(url_for('project.index'))
    
    if request.method == 'POST':
        name = request.form['name']
        code = request.form['code']
        description = request.form['description']
        start_date_str = request.form['start_date']
        end_date_str = request.form['end_date']
        project_type = request.form['project_type']
        project_manager_id = request.form.get('project_manager_id', type=int)
        
        # Validate unique constraints
        if Project.query.filter_by(code=code).first():
            flash('Project with this code already exists', 'error')
            return redirect(url_for('project.add'))
        
        # Parse dates
        from datetime import datetime
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
        # Validate date range
        if start_date > end_date:
            flash('Start date must be before end date', 'error')
            return redirect(url_for('project.add'))
        
        project = Project(
            name=name,
            code=code,
            description=description,
            start_date=start_date,
            end_date=end_date,
            project_type=project_type,
            project_manager_id=project_manager_id
        )
        
        db.session.add(project)
        db.session.commit()
        
        flash('Project added successfully', 'success')
        return redirect(url_for('project.index'))
    
    # Get options for dropdowns
    project_managers = User.query.filter(User.roles.any(name='pm') | User.roles.any(name='admin')).all()
    
    return render_template('project/add.html',
                           project_managers=project_managers)

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    # Check if user has permission to edit projects
    if not (current_user.has_role('admin') or current_user.has_role('pm')):
        flash('You do not have permission to edit projects', 'error')
        return redirect(url_for('project.index'))
    
    project = Project.query.get_or_404(id)
    
    # Check if user is the project manager or an admin
    if not (current_user.has_role('admin') or current_user.id == project.project_manager_id):
        flash('You do not have permission to edit this project', 'error')
        return redirect(url_for('project.index'))
    
    if request.method == 'POST':
        # Check if code already exists for another project
        existing_project = Project.query.filter(Project.code == request.form['code'], Project.id != id).first()
        
        if existing_project:
            flash('Project with this code already exists', 'error')
            return redirect(url_for('project.edit', id=id))
        
        # Parse dates
        from datetime import datetime
        start_date_str = request.form['start_date']
        end_date_str = request.form['end_date']
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
        # Validate date range
        if start_date > end_date:
            flash('Start date must be before end date', 'error')
            return redirect(url_for('project.edit', id=id))
        
        project.name = request.form['name']
        project.code = request.form['code']
        project.description = request.form['description']
        project.start_date = start_date
        project.end_date = end_date
        project.project_type = request.form['project_type']
        project.project_manager_id = request.form.get('project_manager_id', type=int)
        project.status = request.form.get('status', 'active')
        
        db.session.commit()
        flash('Project updated successfully', 'success')
        return redirect(url_for('project.index'))
    
    # Get options for dropdowns
    project_managers = User.query.filter(User.roles.any(name='pm') | User.roles.any(name='admin')).all()
    
    return render_template('project/edit.html',
                           project=project,
                           project_managers=project_managers)

@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    # Check if user has permission to delete projects
    if not (current_user.has_role('admin') or current_user.has_role('pm')):
        flash('You do not have permission to delete projects', 'error')
        return redirect(url_for('project.index'))
    
    project = Project.query.get_or_404(id)
    
    # Check if user is the project manager or an admin
    if not (current_user.has_role('admin') or current_user.id == project.project_manager_id):
        flash('You do not have permission to delete this project', 'error')
        return redirect(url_for('project.index'))
    
    # Check if project has any tasks (assignments)
    project_assignments = ProjectAssignment.query.filter_by(project_id=id).count()
    
    if project_assignments > 0:
        flash('Cannot delete project with task assignments', 'error')
        return redirect(url_for('project.index'))
    
    db.session.delete(project)
    db.session.commit()
    
    flash('Project deleted successfully', 'success')
    return redirect(url_for('project.index'))

# Project assignment routes
@bp.route('/<int:project_id>/assignments')
@login_required
def assignments(project_id):
    # Check if user has permission to view project assignments
    project = Project.query.get_or_404(project_id)
    
    if not (current_user.has_role('admin') or current_user.id == project.project_manager_id):
        flash('You do not have permission to view project assignments', 'error')
        return redirect(url_for('project.index'))
    
    assignments = ProjectAssignment.query.filter_by(project_id=project_id).all()
    project_employees = [pa.employee for pa in assignments]
    
    # Get all employees who are not already assigned to this project
    all_employees = User.query.all()
    available_employees = [emp for emp in all_employees if emp not in project_employees]
    
    return render_template('project/assignments/list.html',
                           project=project,
                           assignments=assignments,
                           available_employees=available_employees)

@bp.route('/<int:project_id>/assign', methods=['POST'])
@login_required
def assign_employee(project_id):
    # Check if user has permission to assign employees
    project = Project.query.get_or_404(project_id)
    
    if not (current_user.has_role('admin') or current_user.id == project.project_manager_id):
        flash('You do not have permission to assign employees to this project', 'error')
        return redirect(url_for('project.index'))
    
    employee_id = request.form.get('employee_id', type=int)
    role = request.form['role']
    start_date_str = request.form['start_date']
    
    # Parse date
    from datetime import datetime
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
    
    # Check if employee is already assigned to this project
    existing_assignment = ProjectAssignment.query.filter_by(
        project_id=project_id,
        employee_id=employee_id
    ).first()
    
    if existing_assignment:
        flash('Employee is already assigned to this project', 'error')
        return redirect(url_for('project.assignments', project_id=project_id))
    
    assignment = ProjectAssignment(
        project_id=project_id,
        employee_id=employee_id,
        role=role,
        start_date=start_date,
        status='active'
    )
    
    db.session.add(assignment)
    db.session.commit()
    
    flash('Employee assigned to project successfully', 'success')
    return redirect(url_for('project.assignments', project_id=project_id))

@bp.route('/assignment/<int:id>/remove')
@login_required
def remove_assignment(id):
    assignment = ProjectAssignment.query.get_or_404(id)
    project_id = assignment.project_id
    
    # Check if user has permission to remove assignment
    project = Project.query.get_or_404(project_id)
    
    if not (current_user.has_role('admin') or current_user.id == project.project_manager_id):
        flash('You do not have permission to remove this assignment', 'error')
        return redirect(url_for('project.index'))
    
    # Check if assignment has any tasks (worklogs)
    from app.models import Worklog
    worklogs = Worklog.query.filter_by(project_id=project_id, employee_id=assignment.employee_id).count()
    
    if worklogs > 0:
        flash('Cannot remove assignment with worklogs', 'error')
        return redirect(url_for('project.assignments', project_id=project_id))
    
    db.session.delete(assignment)
    db.session.commit()
    
    flash('Employee removed from project successfully', 'success')
    return redirect(url_for('project.assignments', project_id=project_id))

@bp.route('/assignment/<int:id>/edit', methods=['POST'])
@login_required
def edit_assignment(id):
    assignment = ProjectAssignment.query.get_or_404(id)
    project_id = assignment.project_id
    
    # Check if user has permission to edit assignment
    project = Project.query.get_or_404(project_id)
    
    if not (current_user.has_role('admin') or current_user.id == project.project_manager_id):
        flash('You do not have permission to edit this assignment', 'error')
        return redirect(url_for('project.index'))
    
    role = request.form['role']
    start_date_str = request.form['start_date']
    end_date_str = request.form.get('end_date')
    
    # Parse dates
    from datetime import datetime
    assignment.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
    
    if end_date_str:
        assignment.end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    
    assignment.role = role
    assignment.status = request.form.get('status', 'active')
    
    db.session.commit()
    
    flash('Assignment updated successfully', 'success')
    return redirect(url_for('project.assignments', project_id=project_id))