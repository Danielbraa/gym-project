from flask import Blueprint, render_template, request, session, redirect, url_for
from sqlalchemy.exc import OperationalError

from .. import db
from ..models import Class, User, Reservation, Subscription, Payment


main_bp = Blueprint('main', __name__)

def auto_renew_if_needed(user_id: int):
    sub = (
        Subscription.query
        .filter_by(user_id=user_id)
        .order_by(Subscription.id.desc())
        .first()
    )
    if not sub:
        return None

    sub.refresh_status()

    if sub.status == "EXPIRED" and sub.auto_renew:
        days = sub.days_for_type()

        # ✅ Validación de pago (automático simulado)
        payment = Payment(
            user_id=user_id,
            subscription_id=sub.id,
            amount=999.0 if days == 365 else 120.0,
            currency="USD",
            status="PAID",
            provider="AUTO_RENEW",
        )
        db.session.add(payment)

        # renovar extendiendo
        sub.renew_extend(days)
        db.session.commit()
    else:
        db.session.commit()

    return sub


@main_bp.route('/')
def index():
    try:
        classes = Class.query.limit(20).all()
    except OperationalError:
        classes = []
    return render_template('index.html', classes=classes)

@main_bp.route("/profile")
def profile():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    user = User.query.get(user_id)
    
    subscription = auto_renew_if_needed(user_id)


    return render_template(
        "profile.html",
        user=user,
        subscription=subscription
    )
