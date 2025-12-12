from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from .. import db
from ..models import User
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        dni = request.form.get('dni')
        if User.query.filter_by(dni=dni).first():
            flash('DNI ya registrado', 'danger')
            return redirect(url_for('auth.register'))
        user = User(
            dni=dni,
            first_name=request.form.get('first_name'),
            last_name=request.form.get('last_name'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            role='client'
        )
        user.set_password(request.form.get('password'))
        db.session.add(user)
        db.session.commit()
        flash('Registrado correctamente', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        dni = request.form.get('dni')
        pw = request.form.get('password')
        user = User.query.filter_by(dni=dni).first()
        if not user or not user.check_password(pw):
            flash('Credenciales inválidas','danger')
            return redirect(url_for('auth.login'))
        session['user_id'] = user.id
        session['role'] = user.role
        flash('Login correcto','success')
        return redirect(url_for('main.index'))
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada','info')
    return redirect(url_for('main.index'))
