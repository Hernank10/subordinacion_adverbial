from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
from flask_login import login_required
import json
import random

bp = Blueprint('practice', __name__)

def load_ejemplos():
    try:
        with open('app/data/ejemplos.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def load_flashcards():
    try:
        with open('app/data/flashcards.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

@bp.route('/practicar')
@login_required
def practicar():
    ejemplos = load_ejemplos()
    if not ejemplos:
        flash('No hay ejemplos disponibles', 'warning')
        return redirect(url_for('main.index'))
    
    random.shuffle(ejemplos)
    return render_template('practicar.html', ejemplos=ejemplos)

@bp.route('/flashcards')
@login_required
def flashcards():
    cards = load_flashcards()
    return render_template('flashcards.html', flashcards=cards)

@bp.route('/ejercicios-100')
@login_required
def ejercicios_100():
    ejemplos = load_ejemplos()
    return render_template('ejercicios_100.html', ejercicios=ejemplos)

@bp.route('/api/ejercicio/<int:ejercicio_id>')
def get_ejercicio(ejercicio_id):
    ejemplos = load_ejemplos()
    ejercicio = next((e for e in ejemplos if e['id'] == ejercicio_id), None)
    if ejercicio:
        return jsonify(ejercicio)
    return jsonify({'error': 'No encontrado'}), 404

@bp.route('/api/verificar', methods=['POST'])
@login_required
def verificar():
    data = request.json
    ejemplos = load_ejemplos()
    ejemplo = next((e for e in ejemplos if e['id'] == data['ejemplo_id']), None)
    
    if not ejemplo:
        return jsonify({'error': 'Ejercicio no encontrado'}), 404
    
    correcto = (
        data['antecedente'].strip().lower() == ejemplo['antecedente'].lower() and
        data['sustitucion'].strip().lower() == ejemplo['sustitucion_adverbio'].lower()
    )
    
    return jsonify({
        'correcto': correcto,
        'antecedente_correcto': ejemplo['antecedente'],
        'sustitucion_correcta': ejemplo['sustitucion_adverbio'],
        'explicacion': ejemplo.get('explicacion', '')
    })
