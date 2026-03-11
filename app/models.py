from flask_login import UserMixin
from app import login_manager
import json
import os
from datetime import datetime

class User(UserMixin):
    def __init__(self, id, username, password_hash, email, is_admin=False):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.email = email
        self.is_admin = is_admin
        self.fecha_registro = datetime.now().isoformat()
        self.estadisticas = {
            'ejercicios_completados': [],
            'ejercicios_intentos': {},
            'flashcards_estudiadas': [],
            'puntuacion_total': 0,
            'rachas': 0,
            'ultima_sesion': None,
            'tiempo_estudio': 0,
            'logros': []
        }
        self.preferencias = {
            'notificaciones': True,
            'modo_oscuro': False,
            'dificultad': 'media'
        }

def load_users():
    try:
        with open('app/data/usuarios.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_user(username, user_data):
    users = load_users()
    users[username] = user_data
    with open('app/data/usuarios.json', 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

@login_manager.user_loader
def load_user(user_id):
    users = load_users()
    for username, data in users.items():
        if str(username) == user_id:
            return User(username, username, data['password_hash'], data['email'], data.get('is_admin', False))
    return None
