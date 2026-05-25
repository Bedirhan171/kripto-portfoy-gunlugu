from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, IntegerField, DecimalField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional

class TradeForm(FlaskForm):
    coin_id = SelectField("Coin Sec", coerce=int, validators=[DataRequired()])
    trade_type = SelectField("Islem Yonu", choices=[("LONG", "LONG"), ("SHORT", "SHORT")], validators=[DataRequired()])
    leverage = IntegerField("Kaldirac (1x - 125x)", validators=[DataRequired(), NumberRange(min=1, max=125)])
    entry_price = DecimalField("Giris Fiyati", validators=[DataRequired(), NumberRange(min=0)])
    exit_price = DecimalField("Cikis Fiyati", validators=[Optional(), NumberRange(min=0)])
    pnl = DecimalField("Gerceklesen Kar/Zarar (PnL)", validators=[Optional()])
    status = SelectField("Durum", choices=[("OPEN", "Acik (OPEN)"), ("CLOSED", "Kapali (CLOSED)")], validators=[DataRequired()])
    feeling = SelectField("Psikoloji (Duygu)", choices=[
        ("NEUTRAL", "Notr"),
        ("FOMO", "FOMO (Firsati Kacirma Korkusu)"),
        ("PANIC", "Panik"),
        ("CONFIDENT", "Emin / Plana Sadik"),
        ("GREED", "Acgozluluk")
    ], default="NEUTRAL", validators=[DataRequired()])
    notes = TextAreaField("Teknik Analiz / Notlar", validators=[Optional()])
    submit = SubmitField("Kaydet")

class DeleteTradeForm(FlaskForm):
    # Bos bir form; yalnizca CSRF korumasi saglamak amaciyla kullanilacak.
    submit = SubmitField("Sil")
