from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from functools import wraps
import json
import os
import random
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_muy_segura'
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Archivo de datos
DATA_FILE = 'data/ejemplos.json'
os.makedirs('data', exist_ok=True)

# ==================== MODELOS ====================
class User(UserMixin):
    def __init__(self, id, username, password_hash, is_admin=False):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.is_admin = is_admin

def load_users():
    try:
        with open('data/users.json', 'r') as f:
            return json.load(f)
    except:
        return {}

def save_user(username, password_hash, is_admin=False):
    users = load_users()
    users[username] = {
        'password_hash': password_hash,
        'is_admin': is_admin,
        'created_at': datetime.now().isoformat()
    }
    with open('data/users.json', 'w') as f:
        json.dump(users, f, indent=2)

@login_manager.user_loader
def load_user(user_id):
    users = load_users()
    for username, data in users.items():
        if str(username) == user_id:
            return User(username, username, data['password_hash'], data.get('is_admin', False))
    return None

# ==================== UTILIDADES JSON ====================
def load_examples():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_examples(examples):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(examples, f, indent=2, ensure_ascii=False)

# ==================== DECORADORES ====================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Acceso restringido a administradores', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== RUTAS PRINCIPALES ====================
@app.route('/')
def index():
    examples = load_examples()
    stats = {
        'total': len(examples),
        'categorias': len(set(e['categoria'] for e in examples)),
        'practicas': session.get('practicas', 0),
        'aciertos': session.get('aciertos', 0)
    }
    return render_template('index.html', stats=stats)

@app.route('/teoria')
def teoria():
    return render_template('teoria.html')

@app.route('/practicar')
def practicar():
    examples = load_examples()
    if not examples:
        flash('No hay ejemplos disponibles. Crea algunos primero.', 'warning')
        return redirect(url_for('crear'))
    
    random.shuffle(examples)
    session['practica_index'] = 0
    session['practica_ejemplos'] = [e['id'] for e in examples]
    session['practica_score'] = 0
    
    return render_template('practicar.html', ejemplo=examples[0])

@app.route('/api/ejemplo/<int:ejemplo_id>')
def get_ejemplo(ejemplo_id):
    examples = load_examples()
    ejemplo = next((e for e in examples if e['id'] == ejemplo_id), None)
    if ejemplo:
        return jsonify(ejemplo)
    return jsonify({'error': 'No encontrado'}), 404

@app.route('/api/verificar', methods=['POST'])
def verificar():
    data = request.json
    examples = load_examples()
    ejemplo = next((e for e in examples if e['id'] == data['ejemplo_id']), None)
    
    if not ejemplo:
        return jsonify({'error': 'Ejemplo no encontrado'}), 404
    
    antecedente_correcto = data['antecedente'].strip().lower() == ejemplo['antecedente'].lower()
    sustitucion_correcta = data['sustitucion'].strip().lower() == ejemplo['sustitucion_adverbio'].lower()
    
    # Actualizar estadísticas de sesión
    session['practicas'] = session.get('practicas', 0) + 1
    if antecedente_correcto and sustitucion_correcta:
        session['aciertos'] = session.get('aciertos', 0) + 1
    
    return jsonify({
        'correcto': antecedente_correcto and sustitucion_correcta,
        'antecedente_correcto': ejemplo['antecedente'],
        'sustitucion_correcta': ejemplo['sustitucion_adverbio']
    })

@app.route('/ejemplos')
def ejemplos():
    examples = load_examples()
    categorias = sorted(set(e['categoria'] for e in examples))
    return render_template('ejemplos.html', ejemplos=examples, categorias=categorias)

@app.route('/crear', methods=['GET', 'POST'])
@login_required
def crear():
    if request.method == 'POST':
        examples = load_examples()
        new_id = max([e['id'] for e in examples], default=0) + 1
        
        new_example = {
            'id': new_id,
            'categoria': request.form['categoria'],
            'principal': request.form['principal'],
            'subordinada': request.form['subordinada'],
            'oracion': f"{request.form['principal']} {request.form['subordinada']}",
            'conjuncion': request.form['conjuncion'],
            'antecedente': request.form['antecedente'],
            'sustitucion_adverbio': request.form['sustitucion'],
            'creado_por': current_user.username,
            'fecha_creacion': datetime.now().isoformat()
        }
        
        examples.append(new_example)
        save_examples(examples)
        
        flash('¡Ejemplo creado exitosamente!', 'success')
        return redirect(url_for('ejemplos'))
    
    return render_template('crear.html')

@app.route('/editar/<int:ejemplo_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar(ejemplo_id):
    examples = load_examples()
    ejemplo = next((e for e in examples if e['id'] == ejemplo_id), None)
    
    if not ejemplo:
        flash('Ejemplo no encontrado', 'danger')
        return redirect(url_for('ejemplos'))
    
    if request.method == 'POST':
        ejemplo.update({
            'categoria': request.form['categoria'],
            'principal': request.form['principal'],
            'subordinada': request.form['subordinada'],
            'oracion': f"{request.form['principal']} {request.form['subordinada']}",
            'conjuncion': request.form['conjuncion'],
            'antecedente': request.form['antecedente'],
            'sustitucion_adverbio': request.form['sustitucion'],
            'editado_por': current_user.username,
            'fecha_edicion': datetime.now().isoformat()
        })
        
        save_examples(examples)
        flash('Ejemplo actualizado exitosamente', 'success')
        return redirect(url_for('ejemplos'))
    
    return render_template('editar.html', ejemplo=ejemplo)

@app.route('/eliminar/<int:ejemplo_id>')
@login_required
@admin_required
def eliminar(ejemplo_id):
    examples = load_examples()
    examples = [e for e in examples if e['id'] != ejemplo_id]
    save_examples(examples)
    flash('Ejemplo eliminado exitosamente', 'success')
    return redirect(url_for('ejemplos'))

# ==================== AUTENTICACIÓN ====================
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_users()
        if username in users:
            flash('El usuario ya existe', 'danger')
            return redirect(url_for('registro'))
        
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        save_user(username, password_hash)
        
        flash('Registro exitoso. Por favor inicia sesión.', 'success')
        return redirect(url_for('login'))
    
    return render_template('registro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_users()
        user_data = users.get(username)
        
        if user_data and bcrypt.check_password_hash(user_data['password_hash'], password):
            user = User(username, username, user_data['password_hash'], user_data.get('is_admin', False))
            login_user(user)
            
            # Primer usuario es admin automáticamente
            if len(users) == 1 and not user_data.get('is_admin'):
                user_data['is_admin'] = True
                save_user(username, user_data['password_hash'], True)
            
            flash(f'Bienvenido {username}!', 'success')
            return redirect(url_for('index'))
        
        flash('Usuario o contraseña incorrectos', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada exitosamente', 'success')
    return redirect(url_for('index'))

# ==================== API REST ====================
@app.route('/api/ejemplos')
def api_ejemplos():
    examples = load_examples()
    categoria = request.args.get('categoria')
    if categoria:
        examples = [e for e in examples if e['categoria'] == categoria]
    return jsonify(examples)

@app.route('/api/ejemplos/random')
def api_random():
    examples = load_examples()
    if examples:
        return jsonify(random.choice(examples))
    return jsonify({'error': 'No hay ejemplos'}), 404

@app.route('/api/estadisticas')
def api_estadisticas():
    examples = load_examples()
    stats = {
        'total': len(examples),
        'por_categoria': {},
        'palabras_clave': []
    }
    
    for e in examples:
        cat = e['categoria']
        stats['por_categoria'][cat] = stats['por_categoria'].get(cat, 0) + 1
    
    return jsonify(stats)

if __name__ == '__main__':
    # Crear admin inicial si no hay usuarios
    if not load_users():
        admin_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
        save_user('admin', admin_hash, is_admin=True)
        print("Usuario admin creado: admin/admin123")
    
    app.run(debug=True)
