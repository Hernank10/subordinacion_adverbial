from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import bcrypt
from app.models import load_users, save_user, User
from datetime import datetime

bp = Blueprint('auth', __name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_users()
        user_data = users.get(username)
        
        if user_data and bcrypt.check_password_hash(user_data['password_hash'], password):
            user = User(username, username, user_data['password_hash'], user_data['email'], user_data.get('is_admin', False))
            login_user(user)
            flash(f'¡Bienvenido {username}!', 'success')
            return redirect(url_for('main.index'))
        
        flash('Usuario o contraseña incorrectos', 'danger')
    
    return render_template('login.html')

@bp.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        users = load_users()
        if username in users:
            flash('El usuario ya existe', 'danger')
            return redirect(url_for('auth.registro'))
        
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        is_admin = len(users) == 0
        
        user_data = {
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'is_admin': is_admin,
            'fecha_registro': datetime.now().isoformat(),
            'estadisticas': {
                'ejercicios_completados': [],
                'ejercicios_intentos': {},
                'flashcards_estudiadas': [],
                'puntuacion_total': 0,
                'rachas': 0,
                'ultima_sesion': None,
                'tiempo_estudio': 0,
                'logros': []
            },
            'preferencias': {
                'notificaciones': True,
                'modo_oscuro': False,
                'dificultad': 'media'
            }
        }
        
        save_user(username, user_data)
        flash('Registro exitoso. Por favor inicia sesión.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('registro.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada exitosamente', 'success')
    return redirect(url_for('main.index'))
