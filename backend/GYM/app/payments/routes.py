from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from datetime import date
from .. import db
from ..models import Payment, Subscription

payments_bp = Blueprint("payments", __name__)  # OJO: sin url_prefix aquí (ya lo pones al registrar)

PLANS = {
    "mensual": {"days": 30, "amount": 120.0, "currency": "USD"},
    "anual": {"days": 365, "amount": 999.0, "currency": "USD"},
}

def require_login():
    return session.get("user_id")


# ✅ 1) Planes del gimnasio
@payments_bp.route("/plans")
def plans():
    return render_template("plans.html", plans=PLANS)


# ✅ 2) Crear suscripción PENDING
@payments_bp.route("/subscribe/<string:sub_type>")
def subscribe(sub_type):
    user_id = require_login()
    if not user_id:
        flash("Debes iniciar sesión", "warning")
        return redirect(url_for("auth.login"))

    sub_type = (sub_type or "").lower()
    if sub_type not in PLANS:
        flash("Plan inválido", "danger")
        return redirect(url_for("payments.plans"))

    sub = Subscription(
        user_id=user_id,
        type=sub_type,
        status="PENDING",
        auto_renew=False,
        start_date=None,
        end_date=None,
    )
    db.session.add(sub)
    db.session.commit()

    flash("Suscripción creada. Selecciona resultado del pago (manual).", "info")
    return redirect(url_for("payments.pay_manual", subscription_id=sub.id))


# ✅ 3) Pago manual con ESTADOS + validación de monto (por plan)
# Usa: ?result=paid | pending | failed
@payments_bp.route("/pay/manual/<int:subscription_id>")
def pay_manual(subscription_id):
    user_id = require_login()
    if not user_id:
        flash("Debes iniciar sesión", "warning")
        return redirect(url_for("auth.login"))

    sub = Subscription.query.get_or_404(subscription_id)
    if sub.user_id != user_id:
        flash("No autorizado", "danger")
        return redirect(url_for("main.profile"))

    plan = PLANS.get((sub.type or "").lower())
    if not plan:
        flash("Plan inválido en suscripción", "danger")
        return redirect(url_for("payments.plans"))

    # estado simulado
    result = (request.args.get("result") or "paid").lower()
    if result not in ("paid", "pending", "failed"):
        result = "paid"

    status_map = {"paid": "PAID", "pending": "PENDING", "failed": "FAILED"}
    status = status_map[result]

    # ✅ VALIDACIÓN DE MONTO: siempre sale del plan, NO del usuario
    amount = float(plan["amount"])
    currency = plan["currency"]
    days = int(plan["days"])

    payment = Payment(
        user_id=user_id,
        subscription_id=sub.id,
        amount=amount,
        currency=currency,
        status=status,
        provider="MANUAL",
    )
    db.session.add(payment)

    if status == "PAID":
        sub.activate(days=days)
        flash("Pago: PAGADO. Suscripción activada.", "success")
    elif status == "PENDING":
        flash("Pago: PENDIENTE. No se activó la suscripción.", "warning")
    else:
        flash("Pago: FALLIDO. No se activó la suscripción.", "danger")

    db.session.commit()
    return redirect(url_for("payments.receipt", payment_id=payment.id))


# ✅ 4) Comprobante (recibo)
@payments_bp.route("/receipt/<int:payment_id>")
def receipt(payment_id):
    user_id = require_login()
    if not user_id:
        flash("Debes iniciar sesión", "warning")
        return redirect(url_for("auth.login"))

    p = Payment.query.get_or_404(payment_id)
    if p.user_id != user_id:
        flash("No autorizado", "danger")
        return redirect(url_for("main.profile"))

    return render_template("receipt.html", p=p)
