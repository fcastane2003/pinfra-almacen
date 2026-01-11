"""
Aplicación principal de Almacén PINFRA v2.0
Sistema de gestión de inventario y requisiciones
"""

import os
from flask import Flask, g, request, render_template, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

# Importaciones locales
from src.config import config
from src.models import db
from src.routes import (
    auth_bp,
    inventario_bp,
    requisiciones_bp,
    usuarios_bp,
    compras_bp,
    reportes_bp,
    configuracion_bp,
    modulos_bp,
    permisos_bp,
    proveedores_bp,
    alertas_bp,
    sistema_bp,
    ia_bp,
)
from src.routes.auditoria import auditoria_bp
from src.routes.acceso import acceso_bp
from src.routes.dashboard import dashboard_bp
from src.routes.prediccion import prediccion_bp
from src.config.logging_config import setup_logging
from src.utils.route_helpers import register_error_handlers
from src.services.inventario_service import InventarioService

# Cargar variables de entorno
load_dotenv()


def create_app(config_env=None):
    """Crear y configurar la aplicación Flask"""
    app = Flask(__name__)

    # Configuración de entorno
    if config_env is None:
        config_env = os.getenv("FLASK_ENV", "development")

    # Aplicar configuración
    app.config.from_object(config[config_env])

    # Configurar logging centralizado
    logger = setup_logging(app)

    # Inicializar extensiones
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app)

    # Configurar límites de rate limiting
    print("[*] Configurando rate limiter...")
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address

    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=[
            "2000 per day",
            "500 per hour",
        ],  # Límites más amplios para desarrollo
    )
    print("[OK] Rate limiter configurado")

    # Registrar blueprints
    print("[*] Registrando blueprints...")
    try:
        app.register_blueprint(auth_bp, url_prefix="/api/auth")
        print("  [OK] auth_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando auth_bp: {e}")

    try:
        app.register_blueprint(inventario_bp, url_prefix="/api/inventario")
        print("  [OK] inventario_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando inventario_bp: {e}")

    try:
        app.register_blueprint(requisiciones_bp, url_prefix="/api/requisiciones")
        print("  [OK] requisiciones_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando requisiciones_bp: {e}")

    try:
        app.register_blueprint(usuarios_bp, url_prefix="/api/usuarios")
        print("  [OK] usuarios_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando usuarios_bp: {e}")

    try:
        app.register_blueprint(compras_bp, url_prefix="/api/compras")
        print("  [OK] compras_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando compras_bp: {e}")

    try:
        app.register_blueprint(reportes_bp, url_prefix="/api/reportes")
        print("  [OK] reportes_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando reportes_bp: {e}")

    try:
        app.register_blueprint(configuracion_bp, url_prefix="/api/configuracion")
        print("  [OK] configuracion_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando configuracion_bp: {e}")

    try:
        app.register_blueprint(modulos_bp)  # Sin prefijo para rutas de páginas HTML
        print("  [OK] modulos_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando modulos_bp: {e}")

    try:
        app.register_blueprint(permisos_bp, url_prefix="/api/permisos")
        print("  [OK] permisos_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando permisos_bp: {e}")

    try:
        app.register_blueprint(proveedores_bp, url_prefix="/api/proveedores")
        print("  [OK] proveedores_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando proveedores_bp: {e}")

    try:
        app.register_blueprint(alertas_bp, url_prefix="/api/alertas")
        print("  [OK] alertas_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando alertas_bp: {e}")

    try:
        app.register_blueprint(sistema_bp, url_prefix="/api/sistema")
        print("  [OK] sistema_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando sistema_bp: {e}")

    try:
        app.register_blueprint(ia_bp, url_prefix="/api/ia")
        print("  [OK] ia_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando ia_bp: {e}")

    try:
        app.register_blueprint(auditoria_bp, url_prefix="/api/auditoria")
        print("  [OK] auditoria_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando auditoria_bp: {e}")

    try:
        app.register_blueprint(acceso_bp, url_prefix="/api/acceso")
        print("  [OK] acceso_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando acceso_bp: {e}")

    try:
        app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
        print("  [OK] dashboard_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando dashboard_bp: {e}")

    try:
        app.register_blueprint(prediccion_bp, url_prefix="/api/prediccion")
        print("  [OK] prediccion_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando prediccion_bp: {e}")

    # Registrar documentación Swagger/OpenAPI
    try:
        from src.docs.swagger import create_api

        create_api(app)
        print("  [OK] docs_bp (Swagger) registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando docs_bp: {e}")

    print("[OK] Blueprints registrados")

    # Agregar cabeceras anti-cache para templates HTML
    @app.after_request
    def add_no_cache_headers(response):
        """Evitar caché en páginas HTML para desarrollo"""
        if response.content_type and "text/html" in response.content_type:
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        return response

    # Registrar rutas raíz para templates HTML
    print("[*] Registrando rutas raíz...")

    @app.route("/")
    def index():
        """Página principal - Login"""
        return render_template("login.html")

    @app.route("/service-worker.js")
    def service_worker():
        """Servir Service Worker desde la raíz para scope completo"""
        return send_from_directory(
            app.static_folder, "service-worker.js", mimetype="application/javascript"
        )

    @app.route("/manifest.json")
    def manifest():
        """Servir manifest desde la raíz"""
        return send_from_directory(app.static_folder, "manifest.json")

    @app.route("/favicon.ico")
    def favicon():
        """Servir favicon desde static"""
        return send_from_directory(
            app.static_folder, "favicon.ico", mimetype="image/x-icon"
        )
        return send_from_directory(
            app.static_folder, "manifest.json", mimetype="application/manifest+json"
        )

    @app.route("/login")
    def login():
        """Página de login"""
        return render_template("login.html")

    @app.route("/dashboard")
    def dashboard():
        """Dashboard principal"""
        return render_template("dashboard.html")

    @app.route("/diagnostico")
    def diagnostico():
        """Página de diagnóstico"""
        return render_template("diagnostico.html")

    @app.route("/auto-diagnostico")
    def auto_diagnostico():
        """Página de auto-diagnóstico"""
        return render_template("auto_diagnostico.html")

    @app.route("/guia-verificacion")
    def guia_verificacion():
        """Guía de verificación"""
        return render_template("guia_verificacion.html")

    # Rutas para módulos
    @app.route("/inventario")
    def modulo_inventario():
        """Página del módulo de inventario"""
        return render_template("modules/inventario.html")

    @app.route("/requisiciones")
    def modulo_requisiciones():
        """Página del módulo de requisiciones - Prototipo nuevo"""
        return render_template("modules/captura_requisiciones.html")

    @app.route("/compras")
    def modulo_compras():
        """Página del módulo de compras"""
        return render_template("modules/compras.html")

    @app.route("/proveedores")
    def modulo_proveedores():
        """Página del módulo de proveedores"""
        return render_template("modules/proveedores.html")

    @app.route("/reportes")
    def modulo_reportes():
        """Página del módulo de reportes"""
        return render_template("modules/reportes.html")

    @app.route("/reportes/avanzados")
    def reportes_avanzado():
        """Página de reportes avanzados con análisis PEPS/FIFO, ciclo de vida, KPIs"""
        return render_template("modules/reportes_mejorado.html")

    @app.route("/usuarios")
    def modulo_usuarios():
        """Página del módulo de usuarios"""
        return render_template("modules/usuarios.html")

    @app.route("/permisos")
    def modulo_permisos():
        """Página del módulo de permisos"""
        return render_template("modules/permisos-mejorado.html")

    @app.route("/configuracion")
    def modulo_configuracion():
        """Página del módulo de configuración"""
        return render_template("modules/configuracion.html")

    @app.route("/ia")
    def modulo_ia():
        """Página del módulo de IA"""
        return render_template("modules/ia.html")

    @app.route("/alertas")
    def modulo_alertas():
        """Página del módulo de alertas"""
        return render_template("modules/alertas_recomendaciones.html")

    @app.route("/captura-requisiciones")
    def captura_requisiciones():
        """Módulo de captura de requisiciones - Producción"""
        return render_template("modules/captura_requisiciones.html")

    print("[OK] Rutas raíz registradas")

    # Registrar manejadores de errores
    register_error_handlers(app)

    # Inicializar servicios
    with app.app_context():
        # Crear tablas si no existen
        db.create_all()

        # Inicializar datos base si es necesario
        from database.init_data import init_db_data

        init_db_data(app)

        # Inicializar servicio de inventario
        InventarioService.initialize()

    @app.before_request
    def before_request():
        """Configurar contexto de usuario antes de cada request"""
        g.usuario_id = None
        g.usuario_nombre = None

    @app.after_request
    def after_request(response):
        """Limpiar contexto después de cada request"""
        return response

    return app


# Crear aplicación para desarrollo
app = create_app()

if __name__ == "__main__":
    # Ejecutar aplicación en modo desarrollo
    app.run(
        host=app.config.get("HOST", "0.0.0.0"),
        port=app.config.get("PORT", 5000),
        debug=app.config.get("DEBUG", True),
    )
