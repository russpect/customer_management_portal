"""Authentication and role-based access control (RBAC) decorators."""
from functools import wraps
from flask import session, request, redirect, url_for, render_template
from repository import UserRepository


def get_current_user():
    """Return the active authenticated User for the current session, or None."""
    user_id = session.get('user_id')
    if not user_id:
        return None
    user = UserRepository.get_by_id(user_id)
    if not user or not user.is_active:
        return None
    return user


def _redirect_to_login():
    next_path = (
        request.full_path.rstrip('?')
        if request.method == 'GET' and request.path != '/'
        else None
    )
    session.clear()
    if next_path:
        session['next_url'] = next_path
    return redirect(url_for('auth.login'))


def login_required(f):
    """Require an active authenticated session."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not get_current_user():
            return _redirect_to_login()
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Require an active authenticated session with the admin role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return _redirect_to_login()
        if not user.is_admin:
            return render_template('403.html'), 403
        return f(*args, **kwargs)
    return decorated_function
