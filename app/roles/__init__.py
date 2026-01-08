from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Role, User

bp = Blueprint('roles', __name__)

@bp.route('/')
@login_required
def index():
    # Check if user has permission to view roles
    if not current_user.has_role('admin'):
        flash('You do not have permission to view roles', 'error')
        return redirect(url_for('dashboard.index'))
    
    roles = Role.query.all()
    return render_template('roles/list.html', roles=roles)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    # Check if user has permission to add roles
    if not current_user.has_role('admin'):
        flash('You do not have permission to add roles', 'error')
        return redirect(url_for('roles.index'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        permissions = request.form.get('permissions', '')  # JSON string of permissions
        
        # Check if role with same name already exists
        if Role.query.filter_by(name=name).first():
            flash('Role with this name already exists', 'error')
            return redirect(url_for('roles.add'))
        
        role = Role(
            name=name,
            description=description,
            permissions=permissions
        )
        
        db.session.add(role)
        db.session.commit()
        
        flash('Role added successfully', 'success')
        return redirect(url_for('roles.index'))
    
    return render_template('roles/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    # Check if user has permission to edit roles
    if not current_user.has_role('admin'):
        flash('You do not have permission to edit roles', 'error')
        return redirect(url_for('roles.index'))
    
    role = Role.query.get_or_404(id)
    
    # Prevent editing of admin role by non-admins
    if role.name == 'admin' and not current_user.has_role('admin'):
        flash('You cannot edit the admin role', 'error')
        return redirect(url_for('roles.index'))
    
    if request.method == 'POST':
        # Check if name already exists for another role
        existing_role = Role.query.filter(Role.name == request.form['name'], Role.id != id).first()
        
        if existing_role:
            flash('Role with this name already exists', 'error')
            return redirect(url_for('roles.edit', id=id))
        
        role.name = request.form['name']
        role.description = request.form['description']
        role.permissions = request.form.get('permissions', '')
        
        db.session.commit()
        flash('Role updated successfully', 'success')
        return redirect(url_for('roles.index'))
    
    return render_template('roles/edit.html', role=role)

@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    # Check if user has permission to delete roles
    if not current_user.has_role('admin'):
        flash('You do not have permission to delete roles', 'error')
        return redirect(url_for('roles.index'))
    
    role = Role.query.get_or_404(id)
    
    # Prevent deletion of admin role or roles with assigned users
    if role.name == 'admin':
        flash('Cannot delete the admin role', 'error')
        return redirect(url_for('roles.index'))
    
    # Check if role has any users assigned
    if role.users:
        flash('Cannot delete role with users assigned to it', 'error')
        return redirect(url_for('roles.index'))
    
    db.session.delete(role)
    db.session.commit()
    
    flash('Role deleted successfully', 'success')
    return redirect(url_for('roles.index'))

# User-role assignment routes
@bp.route('/assign', methods=['GET', 'POST'])
@login_required
def assign_role():
    # Check if user has permission to assign roles
    if not current_user.has_role('admin'):
        flash('You do not have permission to assign roles', 'error')
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        user_ids = request.form.getlist('user_ids')
        role_id = request.form.get('role_id', type=int)
        
        if not user_ids or not role_id:
            flash('Please select users and a role', 'error')
            return redirect(url_for('roles.assign_role'))
        
        role = Role.query.get_or_404(role_id)
        
        for user_id in user_ids:
            user = User.query.get(user_id)
            if user and role not in user.roles:
                user.roles.append(role)
        
        db.session.commit()
        flash(f'Role {role.name} assigned to selected users successfully', 'success')
        return redirect(url_for('roles.assign_role'))
    
    # Get all users and roles for the form
    users = User.query.all()
    roles = Role.query.all()
    
    return render_template('roles/assign.html', users=users, roles=roles)

@bp.route('/revoke/<int:user_id>/<int:role_id>')
@login_required
def revoke_role(user_id, role_id):
    # Check if user has permission to revoke roles
    if not current_user.has_role('admin'):
        flash('You do not have permission to revoke roles', 'error')
        return redirect(url_for('dashboard.index'))
    
    user = User.query.get_or_404(user_id)
    role = Role.query.get_or_404(role_id)
    
    # Prevent revoking admin role from self
    if role.name == 'admin' and user.id == current_user.id:
        flash('You cannot revoke the admin role from yourself', 'error')
        return redirect(url_for('roles.assign_role'))
    
    if role in user.roles:
        user.roles.remove(role)
        db.session.commit()
        flash(f'Role {role.name} revoked from user {user.username} successfully', 'success')
    else:
        flash('Role was not assigned to user', 'error')
    
    return redirect(url_for('roles.assign_role'))

@bp.route('/permissions')
@login_required
def permissions():
    # Check if user has permission to view permissions
    if not current_user.has_role('admin'):
        flash('You do not have permission to view permissions', 'error')
        return redirect(url_for('dashboard.index'))
    
    # This would show detailed permissions for each role
    roles = Role.query.all()
    return render_template('roles/permissions.html', roles=roles)

@bp.route('/export')
@login_required
def export():
    # Check if user has permission to export role assignments
    if not current_user.has_role('admin'):
        flash('You do not have permission to export role assignments', 'error')
        return redirect(url_for('roles.assign_role'))
    
    # In a real app, this would generate an Excel file
    # For now, just redirect back to role assignment page
    flash('Export functionality would be implemented here', 'info')
    return redirect(url_for('roles.assign_role'))

# Permission checking decorator
def require_permission(permission):
    """Decorator to check if user has a specific permission"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            # This is a simplified version - in a real app, you'd have more granular permissions
            # For now, we'll just check if the user has the required role
            if not current_user.has_role(permission):
                flash('You do not have permission to access this resource', 'error')
                return redirect(url_for('dashboard.index'))
            return f(*args, **kwargs)
        decorated_function.__name__ = f.__name__
        return decorated_function
    return decorator