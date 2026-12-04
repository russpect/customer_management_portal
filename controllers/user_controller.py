"""Admin-only user access management controller."""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, current_app
from repository import UserRepository, RoleRepository
from controllers.decorators import admin_required
from view_models import UserManagementViewModel

user_bp = Blueprint('users', __name__)


@user_bp.route('/users')
@admin_required
def manage_users():
    page = max(1, request.args.get('page', 1, type=int))
    per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
    pagination = UserRepository.get_paginated(page=page, per_page=per_page)
    roles = RoleRepository.get_all()
    vm = UserManagementViewModel.from_records(
        users=pagination.items,
        roles=roles,
        current_user_id=session.get('user_id'),
        has_open_tabs=bool(session.get('open_tabs')),
        page=pagination.page,
        total_pages=max(1, pagination.pages),
        total_count=pagination.total,
        has_prev=pagination.has_prev,
        has_next=pagination.has_next,
        prev_page=pagination.prev_num,
        next_page=pagination.next_num,
    )
    return render_template('users.html', vm=vm)


@user_bp.route('/users/add', methods=['POST'])
@admin_required
def add_user():
    username = request.form.get('username', '').strip()
    full_name = request.form.get('full_name', '').strip()
    password = request.form.get('password', '')
    role_id = request.form.get('role_id', type=int)
    is_active = request.form.get('is_active') == 'on'

    if not username or not full_name or not password or not role_id:
        flash('Username, full name, password, and role are required.', 'danger')
        return redirect(url_for('users.manage_users'))

    role = RoleRepository.get_by_id(role_id)
    if not role:
        flash('Selected role does not exist.', 'danger')
        return redirect(url_for('users.manage_users'))

    if UserRepository.get_by_username(username):
        flash(f'Username "{username}" is already in use.', 'danger')
        return redirect(url_for('users.manage_users'))

    UserRepository.create_user(username, password, full_name, role.id, is_active=is_active)
    flash(f'Added user {username} ({role.name.upper()}).', 'success')
    return redirect(url_for('users.manage_users'))


@user_bp.route('/users/<int:user_id>/update', methods=['POST'])
@admin_required
def update_user(user_id):
    user = UserRepository.get_by_id(user_id)
    if not user:
        abort(404)

    username = request.form.get('username', '').strip()
    full_name = request.form.get('full_name', '').strip()
    role_id = request.form.get('role_id', type=int)
    is_active = request.form.get('is_active') == 'on'

    if not username or not full_name or not role_id:
        flash('Username, full name, and role are required.', 'danger')
        return redirect(url_for('users.manage_users'))

    role = RoleRepository.get_by_id(role_id)
    if not role:
        flash('Selected role does not exist.', 'danger')
        return redirect(url_for('users.manage_users'))

    existing = UserRepository.get_by_username(username)
    if existing and existing.id != user.id:
        flash(f'Username "{username}" is already in use.', 'danger')
        return redirect(url_for('users.manage_users'))

    if user.id == session.get('user_id'):
        if not is_active:
            flash('You cannot disable your own active account.', 'danger')
            return redirect(url_for('users.manage_users'))
        if role.name != 'admin':
            flash('You cannot remove Admin role from your own active account.', 'danger')
            return redirect(url_for('users.manage_users'))

    UserRepository.update_user(user, username, full_name, role.id, is_active)
    if user.id == session.get('user_id'):
        session['username'] = user.username
        session['full_name'] = user.full_name
        session['role'] = role.name
    flash(f'Updated user {user.username}.', 'success')
    return redirect(url_for('users.manage_users'))


@user_bp.route('/users/<int:user_id>/reset-password', methods=['POST'])
@admin_required
def reset_user_password(user_id):
    user = UserRepository.get_by_id(user_id)
    if not user:
        abort(404)

    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')

    if not new_password:
        flash('New password is required.', 'danger')
        return redirect(url_for('users.manage_users'))

    if confirm_password and new_password != confirm_password:
        flash('Passwords do not match.', 'danger')
        return redirect(url_for('users.manage_users'))

    UserRepository.reset_password(user, new_password)
    flash(f'Password reset for user {user.username}.', 'success')
    return redirect(url_for('users.manage_users'))


@user_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    user = UserRepository.get_by_id(user_id)
    if not user:
        abort(404)

    if user.id == session.get('user_id'):
        flash('You cannot disable your own active account.', 'danger')
        return redirect(url_for('users.manage_users'))

    new_status = not user.is_active
    UserRepository.set_active(user, new_status)
    status_label = 'enabled' if new_status else 'disabled'
    flash(f'User {user.username} has been {status_label}.', 'success')
    return redirect(url_for('users.manage_users'))
