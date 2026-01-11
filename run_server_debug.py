#!/usr/bin/env python
"""Script para ejecutar Flask en modo debug con mejor manejo de errores"""

import os
import sys
import traceback

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("[*] Iniciando aplicación...")
    from app import app

    print("[OK] Aplicación creada exitosamente")
    print(f"[*] Configuración: {app.config.get('ENV', 'production')}")
    print(f"[*] HOST: {app.config.get('HOST', '127.0.0.1')}")
    print(f"[*] PORT: {app.config.get('PORT', 5000)}")
    print(f"[*] DEBUG: {app.config.get('DEBUG', False)}")

    print("\n[*] Iniciando servidor Flask...")
    print("=" * 60)

    # Ejecutar sin reloader para ver errores en tiempo real
    # Fuerza HOST a 127.0.0.1 en lugar de 0.0.0.0 para que requests() pueda conectar
    app.run(
        host="127.0.0.1",  # Específicamente localhost
        port=5000,
        debug=True,  # Fuerza DEBUG=True para ver errores
        use_reloader=False,  # Desactiva reloader para menos ruido
    )

except Exception as e:
    print(f"\n[ERROR] Fatal error: {e}", file=sys.stderr)
    traceback.print_exc()
    sys.exit(1)
