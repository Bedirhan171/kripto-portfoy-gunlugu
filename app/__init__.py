from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

from config import DevelopmentConfig

from flask_babel import Babel
from flask import request, session

# ---------------------------------------------------------------------------
# Extension instances (created here, initialised inside create_app)
# ---------------------------------------------------------------------------
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def get_locale():
    # if a user is logged in, use the locale from their settings
    if 'lang' in session:
        return session['lang']
    return request.accept_languages.best_match(['en', 'tr'])

babel = Babel()


def create_app(config_class=DevelopmentConfig):
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialise extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    babel.init_app(app, locale_selector=get_locale)

    # Register blueprints
    from app.main import main_bp
    from app.auth import auth_bp
    from app.errors import errors_bp
    from app.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(errors_bp)
    app.register_blueprint(api_bp)

    # Import models so Flask-Migrate / Alembic can discover all tables
    from app import models  # noqa: F401

    return app
