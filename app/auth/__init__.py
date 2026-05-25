from flask import Blueprint

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# Routes are imported at the bottom to avoid circular imports.
from app.auth import routes  # noqa: E402, F401
