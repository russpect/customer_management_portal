"""Authentication controller handling sign-in and sign-out."""
from urllib.parse import urlparse
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from repository import UserRepository
from controllers.decorators import get_current_user

auth_bp = Blueprint('auth', __name__)


def _is_safe_redirect(target):
    if not target:
        return False
    parsed = urlparse(target)
    if target.startswith('//'):
        return False
    return not parsed.netloc or parsed.netloc == request.host


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if get_current_user():
        return redirect(url_for('account.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = UserRepository.get_by_username(username)
        if user and user.check_password(password):
            if not user.is_active:
                flash('This account has been disabled. Please contact an administrator.', 'danger')
                return render_template('login.html')

            next_url = session.pop('next_url', None) or request.args.get('next')
            role_name = user.role_name or 'standard'
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = role_name
            session['full_name'] = user.full_name
            flash(f'Signed in as {user.full_name} ({role_name.upper()}).', 'success')

            if not _is_safe_redirect(next_url):
                next_url = None
            return redirect(next_url or url_for('account.index'))

        flash('Invalid username or password.', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been signed out.', 'info')
    return redirect(url_for('auth.login'))
