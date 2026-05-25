from flask import jsonify
from flask_login import login_required, current_user

from app.api import api_bp
from app.models import Trade


@api_bp.route("/trades", methods=["GET"])
@login_required
def get_trades():
    """
    GET /api/v1/trades
    Returns all trades belonging to the authenticated user as JSON.
    Requires an active session (cookie-based auth).
    """
    trades = Trade.query.filter_by(user_id=current_user.id).order_by(Trade.created_at.desc()).all()

    trades_data = []
    for trade in trades:
        trades_data.append({
            "id": trade.id,
            "coin": trade.coin.symbol,
            "coin_name": trade.coin.name,
            "trade_type": trade.trade_type,
            "leverage": trade.leverage,
            "entry_price": str(trade.entry_price),
            "exit_price": str(trade.exit_price) if trade.exit_price is not None else None,
            "pnl": str(trade.pnl) if trade.pnl is not None else None,
            "status": trade.status,
            "notes": trade.notes,
            "created_at": trade.created_at.isoformat(),
        })

    return jsonify({
        "status": "success",
        "user": current_user.username,
        "count": len(trades_data),
        "trades": trades_data,
    })


# Override Flask-Login's default redirect for API routes
# so unauthenticated requests get JSON 401 instead of redirect to login page
from flask_login import LoginManager
from flask import current_app


@api_bp.before_request
def api_login_required():
    """Return JSON 401 for unauthenticated API requests instead of redirecting."""
    from flask_login import current_user as cu
    if not cu.is_authenticated:
        return jsonify({"status": "error", "message": "Unauthorized. Please log in."}), 401
