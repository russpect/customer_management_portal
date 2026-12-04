"""
Application factory for the Cabot Financial Customer Management Portal.
Wires configuration, database, Blueprints (controllers), ViewModel navigation context,
and global error handlers.
"""
from flask import Flask, render_template, session
from config import Config
from models import db
from repository import UserRepository, AccountRepository
from seed_data import seed_database
from controllers import auth_bp, account_bp, user_bp
from view_models import NavbarViewModel


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    # Register controller Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(user_bp)

    @app.context_processor
    def inject_navigation():
        user_id = session.get('user_id')
        current_user = UserRepository.get_by_id(user_id) if user_id else None
        if current_user and not current_user.is_active:
            current_user = None
        open_tab_refs = session.get('open_tabs', [])
        open_tab_accounts = (
            AccountRepository.get_by_references(open_tab_refs)
            if current_user
            else []
        )
        nav = NavbarViewModel.from_user_and_tabs(current_user, open_tab_accounts)
        return {'nav': nav}

    @app.errorhandler(403)
    def forbidden_error(e):
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def not_found_error(e):
        return render_template('404.html'), 404

    with app.app_context():
        db.create_all()
        seed_database()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
