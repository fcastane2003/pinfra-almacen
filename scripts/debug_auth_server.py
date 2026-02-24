import os
import sys
from flask import Flask

# Asegurar que el paquete 'src' sea importable desde este script
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from src.routes.auth import api_login

# Crear la app usando la fábrica principal para inicializar DB y configuraciones
app = create_app()

# Montar la función existente api_login en /api/auth/login
app.add_url_rule("/api/auth/login", "api_login", api_login, methods=["POST"])


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
