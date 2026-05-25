from flask import render_template, redirect, url_for, flash, request, current_app
from flask_babel import gettext as _
from flask_login import login_user, logout_user, current_user, login_required
from urllib.parse import urlsplit
import os
from werkzeug.utils import secure_filename

from app import db
from app.auth import auth_bp
from app.auth.forms import LoginForm, RegisterForm, ProfileForm
from app.models import User

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
        
    form = RegisterForm()
    if form.validate_on_submit():
        try:
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash(_("Tebrikler, basariyla kayit oldunuz! Simdi giris yapabilirsiniz."), "success")
            return redirect(url_for("auth.login"))
        except Exception as e:
            flash(_("Hata olustu: ") + str(e), "danger")
            import traceback
            traceback.print_exc()
            return redirect(url_for("auth.register"))
        
    return render_template("auth/register.html", title=_("Kayit Ol"), form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
        
    form = LoginForm()
    if form.validate_on_submit():
        try:
            user = User.query.filter_by(username=form.login_id.data).first()
            if user is None:
                user = User.query.filter_by(email=form.login_id.data).first()
                
            if user is None or not user.check_password(form.password.data):
                flash(_("Gecersiz kullanici adi veya sifre."), "danger")
                return redirect(url_for("auth.login"))
                
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get("next")
            if not next_page or urlsplit(next_page).netloc != "":
                next_page = url_for("main.index")
            return redirect(next_page)
        except Exception as e:
            flash(_("Giris Hatasi: ") + str(e), "danger")
            import traceback
            traceback.print_exc()
            return redirect(url_for("auth.login"))
        
    return render_template("auth/login.html", title=_("Giris Yap"), form=form)


@auth_bp.route("/logout")
def logout():
    logout_user()
    flash(_("Basariyla cikis yaptiniz."), "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.bio = form.bio.data
        current_user.starting_balance = form.starting_balance.data or 0.0
        current_user.telegram_chat_id = form.telegram_chat_id.data

        avatar_file = form.avatar.data
        if avatar_file and hasattr(avatar_file, "filename") and avatar_file.filename:
            filename = secure_filename(avatar_file.filename)
            # Prefix with user id to avoid filename collisions
            filename = f"{current_user.id}_{filename}"
            avatars_dir = os.path.join(current_app.root_path, "static", "img", "avatars")
            os.makedirs(avatars_dir, exist_ok=True)
            avatar_file.save(os.path.join(avatars_dir, filename))
            current_user.avatar_filename = filename

        db.session.commit()
        flash(_("Profiliniz basariyla guncellendi."), "success")
        return redirect(url_for("auth.profile"))

    return render_template("auth/profile.html", title=_("Profilim"), form=form)


@auth_bp.route("/reset_password_request", methods=["GET", "POST"])
def reset_password_request():
    try:
        if current_user.is_authenticated:
            return redirect(url_for("main.index"))
            
        from app.auth.forms import ResetPasswordRequestForm
        form = ResetPasswordRequestForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            if user:
                token = user.get_reset_password_token()
                reset_url = url_for("auth.reset_password", token=token, _external=True)
                # Mock email sending by printing to console
                print("=" * 50)
                print(f"SIFRE SIFIRLAMA LINKI (Mock Email for {user.email}):")
                print(reset_url)
                print("=" * 50)
                
            flash(_("Sifre sifirlama baglantisi e-posta adresinize gonderildi (Console'u kontrol edin)."), "info")
            return redirect(url_for("auth.login"))
            
        return render_template("auth/reset_password_request.html", title=_("Sifremi Unuttum"), form=form)
    except Exception as e:
        import traceback
        return f"<pre>{traceback.format_exc()}</pre>", 500


@auth_bp.route("/reset_password/<token>", methods=["GET", "POST"])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
        
    user = User.verify_reset_password_token(token)
    if not user:
        return redirect(url_for("main.index"))
        
    from app.auth.forms import ResetPasswordForm
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        flash(_("Sifreniz basariyla guncellendi. Simdi giris yapabilirsiniz."), "success")
        return redirect(url_for("auth.login"))
        
    return render_template("auth/reset_password.html", title=_("Sifreyi Sifirla"), form=form)
