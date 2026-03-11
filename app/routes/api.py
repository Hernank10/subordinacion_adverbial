from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
import json

bp = Blueprint('api', __name__)

def load_ejemplos():
    try:
        with open('app/data/ejemplos.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

@bp.route('/api/ejemplos')
def get_ejemplos():
    ejemplos = load_ejemplos()
    categoria = request.args.get('categoria')
    if categoria:
        ejemplos = [e for e in ejemplos if e['categoria'].lower() == categoria.lower()]
    return jsonify(ejemplos)

@bp.route('/api/estadisticas')
@login_required
def get_estadisticas():
    from app.models import load_users
    users = load_users()
    user_data = users.get(current_user.username, {})
    return jsonify(user_data.get('estadisticas', {}))
