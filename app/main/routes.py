from flask import render_template, redirect, url_for, flash, request, abort, make_response, current_app
import csv
import io
import requests
from flask_babel import gettext as _
from flask_login import login_required, current_user
from app.main import main_bp
from app import db
from app.models import Trade, Coin, User
from app.main.forms import TradeForm, DeleteTradeForm
import json
from collections import defaultdict

from sqlalchemy import text

@main_bp.route("/update_db")
def update_db():
    try:
        db.session.execute(text("ALTER TABLE users ADD COLUMN starting_balance FLOAT DEFAULT 0.0"))
        db.session.commit()
    except Exception as e:
        print(f"Error 1: {e}")
        db.session.rollback()
    
    try:
        db.session.execute(text("ALTER TABLE users ADD COLUMN telegram_chat_id VARCHAR(50)"))
        db.session.commit()
    except Exception as e:
        print(f"Error 2: {e}")
        db.session.rollback()
    return "DB updated!"

@main_bp.route("/")
@main_bp.route("/index")
def index():
    try:
        if current_user.is_authenticated:
            all_trades = Trade.query.filter_by(user_id=current_user.id).all()
            recent_trades = sorted(all_trades, key=lambda t: t.created_at, reverse=True)[:10]
            total_trades = len(all_trades)
            total_pnl = sum(t.pnl for t in all_trades if t.pnl is not None)

            # Chart 1: Last 7 closed trades PnL bar chart
            closed_trades = [t for t in all_trades if t.status == "CLOSED" and t.pnl is not None]
            closed_trades_sorted = sorted(closed_trades, key=lambda t: t.created_at)[-7:]
            chart_labels = [t.created_at.strftime("%d %b") for t in closed_trades_sorted]
            chart_pnl = [float(t.pnl) for t in closed_trades_sorted]

            # Chart 2: Coin distribution pie chart
            coin_counts = defaultdict(int)
            for t in all_trades:
                coin_counts[t.coin.symbol] += 1
            pie_labels = list(coin_counts.keys())
            pie_data = list(coin_counts.values())
            wallet_balance = (current_user.starting_balance or 0.0) + float(total_pnl)
            
            return render_template(
                "main/dashboard.html",
                title=_("Dashboard"),
                trades=recent_trades,
                total_trades=total_trades,
                total_pnl=total_pnl,
                wallet_balance=wallet_balance,
                chart_labels=json.dumps(chart_labels),
                chart_pnl=json.dumps(chart_pnl),
                pie_labels=json.dumps(pie_labels),
                pie_data=json.dumps(pie_data),
            )
        return render_template("main/landing.html", title=_("Hosgeldiniz"))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"Index Hatasi: {str(e)}", 500

@main_bp.route("/trades")
@login_required
def trades():
    page = request.args.get("page", 1, type=int)
    q = request.args.get("q", "").strip()

    base_query = Trade.query.filter_by(user_id=current_user.id)

    if q:
        # Search in notes (LIKE) OR coin symbol (exact match via join)
        base_query = base_query.join(Coin).filter(
            db.or_(
                Trade.notes.ilike(f"%{q}%"),
                Coin.symbol.ilike(f"%{q}%"),
                Coin.name.ilike(f"%{q}%")
            )
        )

    pagination = base_query.order_by(Trade.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template("main/trades.html", title=_("Islemlerim"), pagination=pagination, q=q)

@main_bp.route("/trade/<int:id>")
@login_required
def trade_detail(id):
    trade = db.session.get(Trade, id)
    if not trade:
        abort(404)
    if trade.user_id != current_user.id:
        abort(403)
        
    delete_form = DeleteTradeForm()
    return render_template("main/trade_detail.html", title=_("Islem Detayi"), trade=trade, delete_form=delete_form)

@main_bp.route("/trade/new", methods=["GET", "POST"])
@login_required
def trade_new():
    form = TradeForm()
    form.coin_id.choices = [(c.id, c.symbol) for c in Coin.query.order_by(Coin.symbol).all()]
    
    if form.validate_on_submit():
        trade = Trade(
            trade_type=form.trade_type.data,
            leverage=form.leverage.data,
            entry_price=form.entry_price.data,
            exit_price=form.exit_price.data,
            pnl=form.pnl.data,
            status=form.status.data,
            feeling=form.feeling.data,
            notes=form.notes.data,
            user_id=current_user.id,
            coin_id=form.coin_id.data
        )
        db.session.add(trade)
        db.session.commit()
        
        # Send Telegram notification if user has a Chat ID
        if current_user.telegram_chat_id:
            try:
                bot_token = current_app.config.get("TELEGRAM_BOT_TOKEN", "")
                if bot_token:
                    coin_sym = dict(form.coin_id.choices).get(form.coin_id.data, "Bilinmeyen")
                    msg = f"🔔 Yeni İşlem Eklendi!\n\nCoin: {coin_sym}\nYön: {form.trade_type.data}\nKaldıraç: {form.leverage.data}x\nGiriş: ${form.entry_price.data}\nDurum: {form.status.data}"
                    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                    requests.post(url, json={"chat_id": current_user.telegram_chat_id, "text": msg}, timeout=3)
            except Exception as e:
                print(f"Telegram bildirim hatasi: {e}")
                
        flash(_("Islem basariyla eklendi."), "success")
        return redirect(url_for("main.trades"))
        
    return render_template("main/trade_form.html", title=_("Yeni Islem Ekle"), form=form)

@main_bp.route("/export/csv")
@login_required
def export_csv():
    # Sadece kullanicinin islemleri
    trades_query = Trade.query.filter_by(user_id=current_user.id).order_by(Trade.created_at.desc()).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Basliklar
    writer.writerow(['ID', 'Date', 'Coin', 'Type', 'Leverage', 'Entry Price', 'Exit Price', 'PnL', 'Status', 'Feeling', 'Notes'])
    
    for t in trades_query:
        writer.writerow([
            t.id,
            t.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            t.coin.symbol if t.coin else '',
            t.trade_type,
            t.leverage,
            t.entry_price,
            t.exit_price or '',
            t.pnl or '',
            t.status,
            t.feeling,
            t.notes or ''
        ])
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=trades_export.csv"
    response.headers["Content-type"] = "text/csv"
    return response

@main_bp.route("/trade/edit/<int:id>", methods=["GET", "POST"])
@login_required
def trade_edit(id):
    trade = db.session.get(Trade, id)
    if not trade:
        abort(404)
    if trade.user_id != current_user.id:
        abort(403)
        
    form = TradeForm(obj=trade)
    form.coin_id.choices = [(c.id, c.symbol) for c in Coin.query.order_by(Coin.symbol).all()]
    
    if form.validate_on_submit():
        trade.coin_id = form.coin_id.data
        trade.trade_type = form.trade_type.data
        trade.leverage = form.leverage.data
        trade.entry_price = form.entry_price.data
        trade.exit_price = form.exit_price.data
        trade.pnl = form.pnl.data
        trade.status = form.status.data
        trade.feeling = form.feeling.data
        trade.notes = form.notes.data
        
        db.session.commit()
        flash(_("Islem basariyla guncellendi."), "success")
        return redirect(url_for("main.trade_detail", id=trade.id))
        
    return render_template("main/trade_form.html", title=_("Islemi Duzenle"), form=form)

@main_bp.route("/trade/delete/<int:id>", methods=["POST"])
@login_required
def trade_delete(id):
    trade = db.session.get(Trade, id)
    if not trade:
        abort(404)
    if trade.user_id != current_user.id:
        abort(403)
        
    form = DeleteTradeForm()
    if form.validate_on_submit():
        db.session.delete(trade)
        db.session.commit()
        flash(_("Islem silindi."), "info")
        
    return redirect(url_for("main.trades"))
@main_bp.route("/stats")
@login_required
def stats():
    trades = Trade.query.filter_by(user_id=current_user.id).all()
    
    total_trades = len(trades)
    winning_trades = sum(1 for t in trades if t.pnl and t.pnl > 0)
    losing_trades = sum(1 for t in trades if t.pnl and t.pnl < 0)
    
    long_trades = [t for t in trades if t.trade_type == 'LONG']
    short_trades = [t for t in trades if t.trade_type == 'SHORT']
    
    long_win = sum(1 for t in long_trades if t.pnl and t.pnl > 0)
    short_win = sum(1 for t in short_trades if t.pnl and t.pnl > 0)
    
    total_pnl = sum(t.pnl for t in trades if t.pnl)
    
    # Kripto para bazli performans
    coin_pnl = {}
    for t in trades:
        if t.pnl:
            sym = t.coin.symbol
            coin_pnl[sym] = coin_pnl.get(sym, 0) + t.pnl
    
    best_coin = max(coin_pnl.items(), key=lambda x: x[1])[0] if coin_pnl else "N/A"
    worst_coin = min(coin_pnl.items(), key=lambda x: x[1])[0] if coin_pnl else "N/A"
    
    stats_data = {
        'total_trades': total_trades,
        'win_rate': (winning_trades / total_trades * 100) if total_trades > 0 else 0,
        'total_pnl': total_pnl,
        'long_win_rate': (long_win / len(long_trades) * 100) if long_trades else 0,
        'short_win_rate': (short_win / len(short_trades) * 100) if short_trades else 0,
        'best_coin': best_coin,
        'worst_coin': worst_coin,
        'coin_labels': list(coin_pnl.keys()),
        'coin_data': list(coin_pnl.values())
    }
    
    return render_template("main/stats.html", title=_("Istatistikler"), stats=stats_data)

@main_bp.route("/set_language/<lang>")
def set_language(lang):
    from flask import session
    if lang in ["en", "tr"]:
        session["lang"] = lang
    return redirect(request.referrer or url_for("main.index"))

@main_bp.route("/leaderboard")
@login_required
def leaderboard():
    users = User.query.all()
    leaderboard_data = []
    
    for u in users:
        user_trades = Trade.query.filter_by(user_id=u.id).all()
        total_pnl = sum(t.pnl for t in user_trades if t.pnl)
        win_trades = sum(1 for t in user_trades if t.pnl and t.pnl > 0)
        total_closed = len([t for t in user_trades if t.pnl is not None])
        win_rate = (win_trades / total_closed * 100) if total_closed > 0 else 0
        
        leaderboard_data.append({
            'username': u.username,
            'avatar_url': u.avatar_url,
            'total_pnl': float(total_pnl),
            'win_rate': float(win_rate),
            'total_trades': len(user_trades)
        })
        
    # Sort by total PnL descending
    leaderboard_data.sort(key=lambda x: x['total_pnl'], reverse=True)
    
    return render_template("main/leaderboard.html", title=_("Liderlik Tablosu"), leaderboard=leaderboard_data)
