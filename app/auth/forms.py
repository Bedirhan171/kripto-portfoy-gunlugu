from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField, FloatField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional
from app.models import User

class RegisterForm(FlaskForm):
    username = StringField(
        "Kullanici Adi",
        validators=[DataRequired(), Length(min=3, max=64)]
    )
    email = StringField(
        "E-posta Adresi",
        validators=[DataRequired(), Email(), Length(max=120)]
    )
    password = PasswordField(
        "Sifre",
        validators=[DataRequired(), Length(min=6)]
    )
    confirm_password = PasswordField(
        "Sifre Tekrar",
        validators=[DataRequired(), EqualTo("password", message="Sifreler eslesmiyor.")]
    )
    submit = SubmitField("Kayit Ol")

    def validate_username(self, field):
        user = User.query.filter_by(username=field.data).first()
        if user:
            raise ValidationError("Bu kullanici adi zaten alinmis. Lutfen baska bir tane secin.")

    def validate_email(self, field):
        user = User.query.filter_by(email=field.data).first()
        if user:
            raise ValidationError("Bu e-posta adresi zaten kayitli. Lutfen baska bir tane deneyin.")


class LoginForm(FlaskForm):
    login_id = StringField(
        "Kullanici Adi veya E-posta",
        validators=[DataRequired()]
    )
    password = PasswordField(
        "Sifre",
        validators=[DataRequired()]
    )
    remember_me = BooleanField("Beni Hatirla")
    submit = SubmitField("Giris Yap")


class ProfileForm(FlaskForm):
    bio = TextAreaField(
        "Hakkimda",
        validators=[Optional(), Length(max=300)],
        render_kw={"rows": 4, "placeholder": "Kendinizden bahsedin..."}
    )
    avatar = FileField(
        "Profil Resmi",
        validators=[FileAllowed(["jpg", "jpeg", "png", "gif", "webp"], "Sadece resim dosyasi yukleyebilirsiniz.")]
    )
    starting_balance = FloatField(
        "Baslangic Bakiyesi ($)",
        validators=[Optional()]
    )
    telegram_chat_id = StringField(
        "Telegram Chat ID",
        validators=[Optional(), Length(max=50)]
    )
    submit = SubmitField("Profili Kaydet")


class ResetPasswordRequestForm(FlaskForm):
    email = StringField(
        "E-posta Adresi",
        validators=[DataRequired(), Email()]
    )
    submit = SubmitField("Sifre Sifirlama Gonder")


class ResetPasswordForm(FlaskForm):
    password = PasswordField(
        "Yeni Sifre",
        validators=[DataRequired(), Length(min=6)]
    )
    confirm_password = PasswordField(
        "Yeni Sifre Tekrar",
        validators=[DataRequired(), EqualTo("password", message="Sifreler eslesmiyor.")]
    )
    submit = SubmitField("Sifreyi Sifirla")
