#!/usr/bin/env python
"""Script simplísimo para ejecutar Flask - sin configuración complicada"""

if __name__ == "__main__":
    from app import app

    print("✓ Aplicación creada")
    print("✓ Iniciando servidor en http://127.0.0.1:5000")
    try:
        app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("✓ Servidor detenido")
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback

        traceback.print_exc()
