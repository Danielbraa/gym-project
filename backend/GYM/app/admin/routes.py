from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from .. import db
from ..models import Class, User, ModificationLog
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Acceso denegado', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrapper

@admin_bp.route('/')
@admin_required
def dashboard():
    classes = Class.query.limit(20).all()
    return render_template('admin/dashboard.html', classes=classes)

@admin_bp.route('/classes/create', methods=['GET','POST'])
@admin_required
def create_class():
    if request.method=='POST':
        c = Class(
            title=request.form.get('title'),
            specialty=request.form.get('specialty'),
            capacity=int(request.form.get('capacity') or 20),
            duration_min=int(request.form.get('duration') or 60),
            price=float(request.form.get('price') or 0.0)
        )
        db.session.add(c)
        db.session.commit()
        flash('Clase creada','success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/create_class.html')

@admin_bp.route('/users')
@admin_required
def list_users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/<int:user_id>/edit', methods=['GET','POST'])
@admin_required
def edit_user(user_id):
    u = User.query.get_or_404(user_id)
    if request.method=='POST':
        old = u.first_name
        u.first_name = request.form.get('first_name')
        u.last_name = request.form.get('last_name')
        db.session.commit()
        # log modification
        log = ModificationLog(entity='user', entity_id=u.id, field='first_name', old_value=old, new_value=u.first_name, changed_by=session.get('role') or 'admin')
        db.session.add(log)
        db.session.commit()
        flash('Usuario modificado','success')
        return redirect(url_for('admin.list_users'))
    return render_template('admin/edit_user.html', user=u)
