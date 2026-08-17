"""
FakturaScanner - Flask Web Application
Main Flask application with Jinja templates, TailwindCSS, and JavaScript
"""
import logging
import os
from datetime import datetime

from flask import Flask, render_template
from flask_login import LoginManager

# Configure logging for debugging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
    ]
)
# Set specific loggers to appropriate levels
# TODO

# Import configuration
from config.settings import APP_NAME, VERSION, UPLOAD_FOLDER, PDF_FOLDER
from config.database import initialize_database

# Import repositories
# tbd

# Import services
# tbd

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)

    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production-flask-login-session-key-2026')

    # Flask-Login initialization
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Musisz być zalogowany, aby uzyskać dostęp do tej strony.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login"""
        if user_id is None:
            return None
        try:
            from repositories.users.user_repository import UserRepository
            user_repo = UserRepository()
            user_row = user_repo.get_by_id(int(user_id))
            if user_row:
                return user_repo.row_to_user(user_row)
        except (ValueError, TypeError):
            # Invalid user_id format
            return None
        except Exception as e:
            logging.error(f"Error loading user {user_id}: {e}")
            return None
        return None

    @app.teardown_appcontext
    def close_db_connection(error):
        """Close database connection at end of request"""
        from config.database import DatabaseConnection
        DatabaseConnection.close_connection()

    # Initialize database
    initialize_database()

    # Initialize repositories
    from config.database import get_database_path 
    # ...tbd

    # Initialize services
    # ...tbd

    # Register blueprints
    from routes.auth.routes import auth_bp
    # ...tbd

    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(auth_bp)  # Auth blueprint already has /auth prefix
    # ...tbd

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('errors/500.html'), 500

    # Context processors
    @app.context_processor
    def inject_globals():
        return {
            'app_name': APP_NAME,
            'version': VERSION,
            'now': datetime.now
        }

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=8083)
