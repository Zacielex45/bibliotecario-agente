import requests
import json

# ============================================
# CONFIGURACIÓN
# ============================================
BASE_URL = "http://localhost:8000"

def test_endpoints():
    print("=" * 60)
    print("🧪 PROBANDO ENDPOINTS DE LA API")
    print("=" * 60)
    
    # ============================================
    # 1. PROBAR /ask/ (Lenguaje natural)
    # ============================================
    print("\n📝 1. Probando /ask/ (Pregunta en lenguaje natural)")
    print("-" * 40)
    
    url = f"{BASE_URL}/ask/"
    payload = {"question": "¿Qué libros hay sobre redes de computadoras?"}
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Respuesta: {data['respuesta'][::]}...")
            print(f"Libros encontrados: {len(data['libros'])}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # ============================================
    # 2. PROBAR /books/busqueda (Búsqueda con filtros)
    # ============================================
    print("\n📝 2. Probando /books/busqueda (Búsqueda con filtros)")
    print("-" * 40)
    
    url = f"{BASE_URL}/books/busqueda"
    params = {"titulo": "Java", "año_min": 2010}
    
    try:
        response = requests.get(url, params=params, timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            libros = response.json()
            print(f"Libros encontrados: {len(libros)}")
            for libro in libros[:len(libros)]:  # Mostrar solo 3
                print(f"  - {libro['titulo']} ({libro['año']})")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # ============================================
    # 3. PROBAR /books/{id} (Detalles de libro)
    # ============================================
    print("\n📝 3. Probando /books/1 (Detalles del libro ID=1)")
    print("-" * 40)
    
    url = f"{BASE_URL}/books/4"
    
    try:
        response = requests.get(url, timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            libro = response.json()
            print(f"Título: {libro['titulo']}")
            print(f"Año: {libro['año']}")
            print(f"Autores: {', '.join([a['nombre'] for a in libro['autores']])}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # ============================================
    # 4. PROBAR /books/{id}/disponibilidad (Disponibilidad)
    # ============================================
    print("\n📝 4. Probando /books/1/disponibilidad (Disponibilidad)")
    print("-" * 40)
    
    url = f"{BASE_URL}/books/1/disponibilidad"
    
    try:
        response = requests.get(url, timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            ejemplares = response.json()
            disponibles = [e for e in ejemplares if e['estado'] == 'Disponible']
            print(f"Total ejemplares: {len(ejemplares)}")
            print(f"Disponibles: {len(disponibles)}")
            for ej in ejemplares[:3]:  # Mostrar solo 3
                print(f"  - Copia {ej['num_copia']}: {ej['estado']} - {ej['signatura']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Pruebas completadas")
    print("=" * 60)

if __name__ == "__main__":
    test_endpoints()