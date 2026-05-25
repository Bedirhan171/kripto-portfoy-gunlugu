from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))


def _utcnow() -> datetime:
    """Return the current UTC time (timezone-aware)."""
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------

class User(UserMixin, db.Model):
    """Registered application user."""

    __tablename__ = "users"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    username: db.Mapped[str] = db.mapped_column(
        db.String(64), unique=True, nullable=False, index=True
    )
    email: db.Mapped[str] = db.mapped_column(
        db.String(120), unique=True, nullable=False, index=True
    )
    password_hash: db.Mapped[str] = db.mapped_column(db.String(256), nullable=False)
    bio: db.Mapped[Optional[str]] = db.mapped_column(db.String(300), nullable=True)
    avatar_filename: db.Mapped[Optional[str]] = db.mapped_column(db.String(200), nullable=True)
    starting_balance: db.Mapped[Optional[float]] = db.mapped_column(db.Float, default=0.0, nullable=True)
    telegram_chat_id: db.Mapped[Optional[str]] = db.mapped_column(db.String(50), nullable=True)
    created_at: db.Mapped[datetime] = db.mapped_column(
        db.DateTime(timezone=True), default=_utcnow, nullable=False
    )

    # Relationships
    trades: db.Mapped[list["Trade"]] = db.relationship(
        "Trade", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )

    # ------------------------------------------------------------------
    # Password helpers
    # ------------------------------------------------------------------

    def set_password(self, raw_password: str) -> None:
        """Hash and store the given plain-text password."""
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        """Return True if *raw_password* matches the stored hash."""
        return check_password_hash(self.password_hash, raw_password)

    @property
    def avatar_url(self) -> str:
        """Return the URL for the user's avatar, or a placeholder if none is set."""
        if self.avatar_filename:
            return f"/static/img/avatars/{self.avatar_filename}"
        return f"https://ui-avatars.com/api/?name={self.username}&background=0D8ABC&color=fff&bold=true&size=128"

    # ------------------------------------------------------------------
    # Token helpers
    # ------------------------------------------------------------------

    def get_reset_password_token(self, expires_in: int = 600) -> str:
        from flask import current_app
        from itsdangerous import URLSafeTimedSerializer
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        return s.dumps({'reset_password': self.id})

    @staticmethod
    def verify_reset_password_token(token: str) -> Optional["User"]:
        from flask import current_app
        from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
        
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        try:
            data = s.loads(token, max_age=600)
            id = data['reset_password']
        except (SignatureExpired, BadSignature):
            return None
        return db.session.get(User, id)

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


# ---------------------------------------------------------------------------
# Coin
# ---------------------------------------------------------------------------

class Coin(db.Model):
    """A tradable crypto asset (e.g. BTC, ETH, IO)."""

    __tablename__ = "coins"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    symbol: db.Mapped[str] = db.mapped_column(
        db.String(20), unique=True, nullable=False, index=True
    )
    name: db.Mapped[str] = db.mapped_column(db.String(100), nullable=False)

    # Relationships
    trades: db.Mapped[list["Trade"]] = db.relationship(
        "Trade", back_populates="coin", cascade="all, delete-orphan", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Coin id={self.id} symbol={self.symbol!r} name={self.name!r}>"


# ---------------------------------------------------------------------------
# Trade
# ---------------------------------------------------------------------------

class Trade(db.Model):
    """A single leveraged long or short position."""

    __tablename__ = "trades"

    # Valid choices — enforced at the Python level; SQLite ignores CHECK
    TRADE_TYPE_LONG = "LONG"
    TRADE_TYPE_SHORT = "SHORT"
    STATUS_OPEN = "OPEN"
    STATUS_CLOSED = "CLOSED"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)

    trade_type: db.Mapped[str] = db.mapped_column(
        db.String(5),
        db.CheckConstraint("trade_type IN ('LONG', 'SHORT')", name="ck_trade_type"),
        nullable=False,
    )
    leverage: db.Mapped[int] = db.mapped_column(
        db.Integer, nullable=False, default=1
    )
    entry_price: db.Mapped[float] = db.mapped_column(
        db.Numeric(18, 8), nullable=False
    )
    exit_price: db.Mapped[Optional[float]] = db.mapped_column(
        db.Numeric(18, 8), nullable=True
    )
    pnl: db.Mapped[Optional[float]] = db.mapped_column(
        db.Numeric(18, 8), nullable=True
    )
    notes: db.Mapped[Optional[str]] = db.mapped_column(db.Text, nullable=True)
    feeling: db.Mapped[str] = db.mapped_column(
        db.String(20), nullable=False, default="NEUTRAL"
    )
    status: db.Mapped[str] = db.mapped_column(
        db.String(6),
        db.CheckConstraint("status IN ('OPEN', 'CLOSED')", name="ck_status"),
        nullable=False,
        default=STATUS_OPEN,
    )
    created_at: db.Mapped[datetime] = db.mapped_column(
        db.DateTime(timezone=True), default=_utcnow, nullable=False
    )

    # Foreign keys
    user_id: db.Mapped[int] = db.mapped_column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    coin_id: db.Mapped[int] = db.mapped_column(
        db.Integer, db.ForeignKey("coins.id"), nullable=False, index=True
    )

    # Relationships
    user: db.Mapped["User"] = db.relationship("User", back_populates="trades")
    coin: db.Mapped["Coin"] = db.relationship("Coin", back_populates="trades")

    def __repr__(self) -> str:
        return (
            f"<Trade id={self.id} type={self.trade_type!r} "
            f"coin={self.coin_id} status={self.status!r}>"
        )
