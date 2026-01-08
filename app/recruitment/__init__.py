from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import User, Department, Position

bp = Blueprint('recruitment', __name__)

@bp.route('/')
@login_required
def index():
    # Check if user has permission to view recruitment
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to view recruitment', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get filter parameters
    status_filter = request.args.get('status', '')
    position_filter = request.args.get('position', type=int)
    department_filter = request.args.get('department', type=int)
    
    # For recruitment, we'll consider "candidates" as users with a special "candidate" role
    # In a real system, you might have a separate Candidate model
    candidates = User.query.join(User.roles).filter(User.roles.any(name='candidate'))
    
    if status_filter and status_filter != 'all':
        # In this example, we'll consider status as 'pending', 'interview', 'accepted', 'rejected'
        # We'll use a custom field or role to track this
        if status_filter == 'pending':
            candidates = candidates.filter(User.status == 'pending')
        elif status_filter == 'interview':
            candidates = candidates.filter(User.status == 'interview')
        elif status_filter == 'accepted':
            candidates = candidates.filter(User.status == 'accepted')
        elif status_filter == 'rejected':
            candidates = candidates.filter(User.status == 'rejected')
    
    if position_filter:
        # In a real system, you might have applications that link to positions
        pass
    
    if department_filter:
        # In a real system, applications might be linked to departments
        pass
    
    candidates = candidates.all()
    
    # Get options for filters
    positions = Position.query.all()
    departments = Department.query.all()
    
    return render_template('recruitment/list.html',
                           candidates=candidates,
                           positions=positions,
                           departments=departments,
                           filters={
                               'status': status_filter,
                               'position': position_filter,
                               'department': department_filter
                           })

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    # Check if user has permission to add candidates
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to add candidates', 'error')
        return redirect(url_for('recruitment.index'))
    
    if request.method == 'POST':
        # Get form data for candidate
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone', '')
        position_id = request.form.get('position_id', type=int)
        department_id = request.form.get('department_id', type=int)
        applied_position = request.form.get('applied_position', '')
        notes = request.form.get('notes', '')
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('A user with this email already exists', 'error')
            return redirect(url_for('recruitment.add'))
        
        # Create a new user with candidate role
        candidate = User(
            username=email,  # Use email as username for candidates
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            status='pending',  # Default status for new candidates
            applied_position=applied_position,  # Position they applied for
            notes=notes
        )
        
        # Set relationships if provided
        if department_id:
            candidate.department_id = department_id
        if position_id:
            candidate.position_id = position_id
        
        # In a real system, you would add the 'candidate' role
        # For now, we'll just set a special status
        candidate.recruitment_status = 'pending'
        
        db.session.add(candidate)
        db.session.commit()
        
        flash('Candidate added successfully', 'success')
        return redirect(url_for('recruitment.index'))
    
    # Get options for dropdowns
    positions = Position.query.all()
    departments = Department.query.all()
    
    return render_template('recruitment/add.html',
                           positions=positions,
                           departments=departments)

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    # Check if user has permission to edit candidates
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to edit candidates', 'error')
        return redirect(url_for('recruitment.index'))
    
    candidate = User.query.get_or_404(id)
    
    if request.method == 'POST':
        # Update candidate information
        candidate.first_name = request.form['first_name']
        candidate.last_name = request.form['last_name']
        candidate.email = request.form['email']
        candidate.phone = request.form.get('phone', '')
        candidate.applied_position = request.form.get('applied_position', '')
        candidate.notes = request.form.get('notes', '')
        candidate.status = request.form.get('status', 'pending')
        
        # Update relationships if provided
        department_id = request.form.get('department_id', type=int)
        position_id = request.form.get('position_id', type=int)
        
        candidate.department_id = department_id if department_id else None
        candidate.position_id = position_id if position_id else None
        
        db.session.commit()
        flash('Candidate updated successfully', 'success')
        return redirect(url_for('recruitment.index'))
    
    # Get options for dropdowns
    positions = Position.query.all()
    departments = Department.query.all()
    
    return render_template('recruitment/edit.html',
                           candidate=candidate,
                           positions=positions,
                           departments=departments)

@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    # Check if user has permission to delete candidates
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to delete candidates', 'error')
        return redirect(url_for('recruitment.index'))
    
    candidate = User.query.get_or_404(id)
    
    db.session.delete(candidate)
    db.session.commit()
    
    flash('Candidate deleted successfully', 'success')
    return redirect(url_for('recruitment.index'))

@bp.route('/change-status/<int:id>', methods=['POST'])
@login_required
def change_status(id):
    # Check if user has permission to change candidate status
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to change candidate status', 'error')
        return redirect(url_for('recruitment.index'))
    
    candidate = User.query.get_or_404(id)
    new_status = request.form['status']
    valid_statuses = ['pending', 'interview', 'accepted', 'rejected']
    
    if new_status not in valid_statuses:
        flash('Invalid status', 'error')
        return redirect(url_for('recruitment.index'))
    
    candidate.status = new_status
    db.session.commit()
    
    flash(f'Candidate status changed to {new_status}', 'success')
    return redirect(url_for('recruitment.index'))

@bp.route('/jobs')
@login_required
def jobs():
    # Check if user has permission to view job listings
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to view job listings', 'error')
        return redirect(url_for('dashboard.index'))
    
    # In a real system, you would have a Job model
    # For now, we'll just list available positions
    positions = Position.query.filter_by(status='active').all()
    departments = Department.query.filter_by(status='active').all()
    
    return render_template('recruitment/jobs.html',
                           positions=positions,
                           departments=departments)

@bp.route('/jobs/add', methods=['GET', 'POST'])
@login_required
def add_job():
    # Check if user has permission to add job listings
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to add job listings', 'error')
        return redirect(url_for('recruitment.jobs'))
    
    if request.method == 'POST':
        title = request.form['title']
        department_id = request.form.get('department_id', type=int)
        position_id = request.form.get('position_id', type=int)
        description = request.form['description']
        requirements = request.form['requirements']
        status = request.form.get('status', 'active')
        
        # In a real system, you would create a Job model
        # For now, we'll just update the position
        position = Position.query.get_or_404(position_id)
        position.name = title
        position.description = f"{description}\n\nRequirements:\n{requirements}"
        position.status = status
        
        db.session.commit()
        
        flash('Job listing updated successfully', 'success')
        return redirect(url_for('recruitment.jobs'))
    
    # Get options for dropdowns
    positions = Position.query.all()
    departments = Department.query.all()
    
    return render_template('recruitment/add_job.html',
                           positions=positions,
                           departments=departments)