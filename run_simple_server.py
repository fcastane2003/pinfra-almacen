#!/usr/bin/env python3
"""
Servidor simple para REPORTES - diagnóstico
"""
import os
import sys
from flask import Flask, render_template
from flask_cors import CORS

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)


@app.route("/")
def index():
    return "Servidor OK"


@app.route("/reportes")
def reportes():
    return render_template("modules/reportes.html")


if __name__ == "__main__":
    print("[INFO] Iniciando servidor en http://127.0.0.1:5000")
    print("[INFO] Prueba: http://localhost:5000/reportes")
    try:
        app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
