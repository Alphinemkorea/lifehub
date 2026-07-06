from flask import Flask

from config import Config
from app.extensions import db, login_manager, migrate
from app.routes.dashboard import dashboard


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    @login_manager.user_loader
    def load_user(user_id):
        return None

    app.register_blueprint(dashboard)

    return app