#!/usr/bin/env python3
import json
import os

def init_ejemplos():
    """Inicializar los 100 ejemplos de subordinación adverbial"""
    ejemplos = []
    
    categorias = ['Lugar', 'Tiempo', 'Modo', 'Comparación', 'Consecutivas', 'Concesivas']
    conjunciones = {
        'Lugar': 'donde',
        'Tiempo': 'cuando',
        'Modo': 'como',
        'Comparación': 'más... que',
        'Consecutivas': 'tanto... que',
        'Concesivas': 'aunque'
    }
    sustituciones = {
        'Lugar': 'allí',
        'Tiempo': 'entonces',
        'Modo': 'así',
        'Comparación': 'similarmente',
        'Consecutivas': 'extremadamente',
        'Concesivas': 'igualmente'
    }
    antecedentes = {
        'Lugar': 'lugar donde ocurre la acción',
        'Tiempo': 'momento en que ocurre',
        'Modo': 'manera de realizar la acción',
        'Comparación': 'elemento comparado',
        'Consecutivas': 'intensidad de la acción',
        'Concesivas': 'obstáculo u oposición'
    }
    
    for i in range(1, 101):
        cat_index = i % 6
        cat = categorias[cat_index]
        
        ejemplos.append({
            "id": i,
            "categoria": cat,
            "oracion": f"Ejemplo {i} de {cat.lower()}.",
            "principal": f"Parte principal {i}",
            "subordinada": f"subordinada de {cat.lower()}",
            "conjuncion": conjunciones[cat],
            "antecedente": f"{antecedentes[cat]} - ejemplo {i}",
            "sustitucion_adverbio": sustituciones[cat],
            "explicacion": f"Este es un ejemplo de subordinación adverbial de {cat.lower()}. La conjunción '{conjunciones[cat]}' introduce la subordinada."
        })
    
    os.makedirs('app/data', exist_ok=True)
    with open('app/data/ejemplos.json', 'w', encoding='utf-8') as f:
        json.dump(ejemplos, f, ensure_ascii=False, indent=2)
    print(f"✅ Creados {len(ejemplos)} ejemplos")

def init_flashcards():
    """Inicializar flashcards"""
    flashcards = [
        {
            "id": 1,
            "categoria": "Lugar",
            "pregunta": "¿Qué tipo de subordinada introduce 'donde'?",
            "respuesta": "Subordinada adverbial de lugar",
            "consejo": "Indica ubicación espacial - responde a la pregunta ¿dónde?"
        },
        {
            "id": 2,
            "categoria": "Tiempo",
            "pregunta": "¿Qué tipo de subordinada introduce 'cuando'?",
            "respuesta": "Subordinada adverbial de tiempo",
            "consejo": "Indica momento temporal - responde a la pregunta ¿cuándo?"
        },
        {
            "id": 3,
            "categoria": "Modo",
            "pregunta": "¿Qué tipo de subordinada introduce 'como'?",
            "respuesta": "Subordinada adverbial de modo",
            "consejo": "Indica la manera de hacer algo - responde a ¿cómo?"
        },
        {
            "id": 4,
            "categoria": "Comparación",
            "pregunta": "¿Qué tipo de subordinada usa 'más... que'?",
            "respuesta": "Subordinada adverbial comparativa",
            "consejo": "Establece comparaciones de superioridad, igualdad o inferioridad"
        },
        {
            "id": 5,
            "categoria": "Consecutivas",
            "pregunta": "¿Qué tipo de subordinada usa 'tanto... que'?",
            "respuesta": "Subordinada adverbial consecutiva",
            "consejo": "Expresa la consecuencia de una acción"
        },
        {
            "id": 6,
            "categoria": "Concesivas",
            "pregunta": "¿Qué tipo de subordinada introduce 'aunque'?",
            "respuesta": "Subordinada adverbial concesiva",
            "consejo": "Expresa un obstáculo que no impide la acción principal"
        }
    ]
    
    # Agregar más flashcards
    for i in range(7, 13):
        cat = categorias[i % 6]
        flashcards.append({
            "id": i,
            "categoria": cat,
            "pregunta": f"¿Cuál es la función de la subordinada de {cat.lower()}?",
            "respuesta": f"Indica {cat.lower()} en la oración",
            "consejo": f"Busca palabras como '{conjunciones[cat]}' para identificarla"
        })
    
    with open('app/data/flashcards.json', 'w', encoding='utf-8') as f:
        json.dump(flashcards, f, ensure_ascii=False, indent=2)
    print(f"✅ Creadas {len(flashcards)} flashcards")

def init_usuarios():
    """Inicializar archivo de usuarios vacío"""
    if not os.path.exists('app/data/usuarios.json'):
        with open('app/data/usuarios.json', 'w', encoding='utf-8') as f:
            json.dump({}, f)
        print("✅ Archivo de usuarios creado")
    else:
        print("📁 Archivo de usuarios ya existe")

def create_admin_user():
    """Crear usuario administrador por defecto"""
    from app import bcrypt
    from app.models import save_user
    
    # Verificar si ya existe admin
    with open('app/data/usuarios.json', 'r', encoding='utf-8') as f:
        users = json.load(f)
    
    if 'admin' not in users:
        password_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
        admin_data = {
            'username': 'admin',
            'email': 'admin@subordinacion.com',
            'password_hash': password_hash,
            'is_admin': True,
            'fecha_registro': '2024-01-01T00:00:00',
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
        save_user('admin', admin_data)
        print("✅ Usuario admin creado (admin/admin123)")
    else:
        print("👤 Usuario admin ya existe")

if __name__ == '__main__':
    print("🚀 Inicializando datos de la aplicación...")
    print("-" * 40)
    
    # Asegurar que existe la carpeta data
    os.makedirs('app/data', exist_ok=True)
    
    categorias = ['Lugar', 'Tiempo', 'Modo', 'Comparación', 'Consecutivas', 'Concesivas']
    conjunciones = {
        'Lugar': 'donde',
        'Tiempo': 'cuando',
        'Modo': 'como',
        'Comparación': 'más... que',
        'Consecutivas': 'tanto... que',
        'Concesivas': 'aunque'
    }
    
    init_ejemplos()
    init_flashcards()
    init_usuarios()
    
    # Intentar crear admin (requiere bcrypt)
    try:
        from app import bcrypt
        create_admin_user()
    except ImportError:
        print("⚠️  No se pudo crear admin - ejecuta 'pip install flask-bcrypt'")
    
    print("-" * 40)
    print("🎉 Datos inicializados correctamente")
    print("\n📂 Archivos creados en app/data/:")
    for file in os.listdir('app/data'):
        if file.endswith('.json'):
            size = os.path.getsize(f'app/data/{file}')
            print(f"   📄 {file} ({size} bytes)")
