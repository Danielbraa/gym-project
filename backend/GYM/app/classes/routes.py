from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import date

from .. import db
from ..models import Class, Reservation, Subscription

classes_bp = Blueprint('classes', __name__)

def user_has_active_subscription(user_id: int) -> bool:
    sub = (
        Subscription.query
        .filter_by(user_id=user_id)
        .order_by(Subscription.id.desc())
        .first()
    )

    if not sub:
        return False

    # refresca estado si venció
    sub.refresh_status()
    db.session.commit()

    return sub.status == "ACTIVE" and sub.end_date and date.today() <= sub.end_date


@classes_bp.route('/')
def list_classes():
    classes = Class.query.all()
    return render_template('classes.html', classes=classes)


@classes_bp.route('/<int:class_id>')
def class_detail(class_id):
    c = Class.query.get_or_404(class_id)
    return render_template('class_detail.html', c=c)


@classes_bp.route('/<int:class_id>/reserve', methods=['POST'])
def reserve(class_id):
    user_id = session.get('user_id')

    if not user_id:
        flash('Debes iniciar sesión', 'warning')
        return redirect(url_for('auth.login'))

    # ✅ BLOQUEO POR SUSCRIPCIÓN
    if not user_has_active_subscription(user_id):
        flash('Tu suscripción no está activa. Renueva para reservar clases.', 'danger')
        return redirect(url_for('main.profile'))  # ajusta si tu perfil tiene otro endpoint

    c = Class.query.get_or_404(class_id)

    # simple capacity check
    count = Reservation.query.filter_by(class_id=class_id, status='active').count()
    if count >= c.capacity:
        flash('Clase llena', 'danger')
        return redirect(url_for('classes.class_detail', class_id=class_id))

    r = Reservation(user_id=user_id, class_id=class_id)
    db.session.add(r)
    db.session.commit()

    flash('Reserva registrada', 'success')
    return redirect(url_for('classes.class_detail', class_id=class_id))
