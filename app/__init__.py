from flask import Flask
from flask_login import current_user
from config import Config
from app.extensions import db, login_manager, migrate
from app.models import User, Notification

# Importing Blueprints
from app.routes.dashboard import dashboard
from app.routes.health import health
from app.auth.routes import auth
from app.finance.routes import finance
from app.routes.education import education_bp
from app.routes.social import social_bp
from app.profile.routes import profile_bp

def create_app():
    # Initialize the Flask application
    app = Flask(__name__)
    
    # Load configuration from Config class
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Configure Login Manager
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "info"

    # User loader callback for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Registering Blueprints
    app.register_blueprint(dashboard)
    app.register_blueprint(auth)
    app.register_blueprint(health)
    app.register_blueprint(finance)
    app.register_blueprint(education_bp)
    app.register_blueprint(social_bp)
    app.register_blueprint(profile_bp)

    @app.context_processor
    def inject_notifications():

        if current_user.is_authenticated:

            notifications = (
                Notification.query
                .filter_by(
                    user_id=current_user.id
                )
                .order_by(
                    Notification.created_at.desc()
                )
                .all()
            )

            unread_count = sum(
                1 for n in notifications if not n.is_read
            )

        else:

            notifications = []

            unread_count = 0

        return dict(

            notifications=notifications,

            unread_count=unread_count

        )

    # Return the application instance
    return app