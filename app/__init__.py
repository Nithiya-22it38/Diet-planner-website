"""
Diet Planner Application Factory.
Initializes the Flask application with all blueprints and extensions.
"""
from flask import Flask, session
from config.config import get_config
from app.database import init_db, get_db_connection
import os


def create_app(config_env='development'):
    """
    Create and configure the Flask application.
    
    Args:
        config_env (str): Environment configuration ('development', 'production', 'testing')
    
    Returns:
        Flask: Configured Flask application instance
    """
    # Get the root directory of the project
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    app = Flask(
        __name__,
        template_folder=os.path.join(root_dir, 'templates'),
        static_folder=os.path.join(root_dir, 'static')
    )
    
    # Load configuration
    config = get_config(config_env)
    app.config.from_object(config)
    
    # Initialize database
    with app.app_context():
        init_db(app)
    
    # Register blueprints
    from app.main.routes import main_bp
    from app.auth.routes import auth_bp
    from app.meals.routes import meals_bp
    from app.api.routes import api_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(meals_bp, url_prefix='/meals')
    app.register_blueprint(api_bp, url_prefix='/api')

    @app.context_processor
    def inject_user_status():
        return {
            'is_authenticated': 'user_id' in session,
            'current_username': session.get('username')
        }
    
    # Register error handlers
    register_error_handlers(app)
    
    return app


def register_error_handlers(app):
    """Register custom error handlers."""
    
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Resource not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return {'error': 'Internal server error'}, 500
