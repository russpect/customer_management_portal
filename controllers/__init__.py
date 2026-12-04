"""
Controllers package.
Each module defines a Flask Blueprint responsible for a single functional area.
"""
from controllers.auth_controller import auth_bp
from controllers.account_controller import account_bp
from controllers.user_controller import user_bp

__all__ = ['auth_bp', 'account_bp', 'user_bp']
