"""
Aplicacion principal de Almacen PINFRA v2.0
Sistema de gestion de inventario y requisiciones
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
from src.routes.reportes_peps import reportes_peps_bp
from src.routes.reportes_auditoria import reportes_auditoria_bp
from src.config.logging_config import setup_logging
from src.utils.route_helpers import register_error_handlers
from src.services.inventario_service import InventarioService

# Cargar variables de entorno
load_dotenv()


def create_app(config_env=None):
    """Crear y configurar la aplicacion Flask"""
    app = Flask(__name__)

    # Configuracion de entorno
    if config_env is None:
        config_env = os.getenv("FLASK_ENV", "development")

    # Aplicar configuracion
    app.config.from_object(config[config_env])

    # Deshabilitar caché de Jinja2 para desarrollo
    app.config["TEMPLATES_AUTO_RELOAD"] = True
    app.jinja_env.cache = None
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0  # No cachear archivos estáticos

    # Middleware para prevenir caché de navegador
    @app.after_request
    def add_no_cache_headers(response):
        response.headers["Cache-Control"] = (
            "no-store, no-cache, must-revalidate, max-age=0"
        )
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

    # Configurar logging centralizado
    logger = setup_logging(app)

    # Inicializar extensiones
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app)

    # Configurar limites de rate limiting
    print("[*] Configurando rate limiter...")
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address

    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=[
            "20000 per day",
            "5000 per hour",
        ],
    )
    print("[OK] Rate limiter configurado")

    # Registrar blueprints
    print("[*] Registrando blueprints...")
    blueprints_list = [
        (auth_bp, "/api/auth"),
        (inventario_bp, "/api/inventario"),
        (requisiciones_bp, "/api/requisiciones"),
        (usuarios_bp, "/api/usuarios"),
        (compras_bp, "/api/compras"),
        (reportes_bp, "/api/reportes"),
        (configuracion_bp, "/api/configuracion"),
        (permisos_bp, "/api/permisos"),
        (proveedores_bp, "/api/proveedores"),
        (alertas_bp, "/api/alertas"),
        (sistema_bp, "/api/sistema"),
        (ia_bp, "/api/ia"),
        (auditoria_bp, "/api/auditoria"),
        (acceso_bp, "/api/acceso"),
        (dashboard_bp, "/api/dashboard"),
        (prediccion_bp, "/api/prediccion"),
        (reportes_peps_bp, "/api/reportes-peps"),
        (reportes_auditoria_bp, "/api/reportes-auditoria"),
    ]

    for bp, prefix in blueprints_list:
        try:
            app.register_blueprint(bp, url_prefix=prefix)
            print(f"  [OK] {bp.name} registrado")
        except Exception as e:
            print(f"  [ERROR] Error registrando {bp.name}: {e}")

    try:
        app.register_blueprint(modulos_bp)
        print("  [OK] modulos_bp registrado")
    except Exception as e:
        print(f"  [ERROR] Error registrando modulos_bp: {e}")

    # Registrar documentacion Swagger/OpenAPI
    try:
        from src.docs.swagger import create_api

        create_api(app)
        print("  [OK] docs_bp (Swagger) registrado")
    except Exception as e:
        print(f"  [WARNING] docs no disponible: {e}")

    print("[OK] Blueprints registrados")

    # Agregar cabeceras anti-cache para templates HTML
    @app.after_request
    def add_no_cache_headers(response):
        """Evitar cache en paginas HTML"""
        if response.content_type and "text/html" in response.content_type:
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        return response

    # Registrar rutas raiz para templates HTML
    print("[*] Registrando rutas raiz...")

    @app.route("/")
    def index():
        return render_template("login.html")

    @app.route("/service-worker.js")
    def service_worker():
        return send_from_directory(
            app.static_folder, "service-worker.js", mimetype="application/javascript"
        )

    @app.route("/manifest.json")
    def manifest():
        return send_from_directory(app.static_folder, "manifest.json")

    @app.route("/favicon.ico")
    def favicon():
        return send_from_directory(
            app.static_folder, "favicon.ico", mimetype="image/x-icon"
        )

    @app.route("/login")
    def login():
        return render_template("login.html")

    @app.route("/dashboard")
    def dashboard():
        return render_template("dashboard.html")

    @app.route("/diagnostico")
    def diagnostico():
        return render_template("diagnostico.html")

    @app.route("/auto-diagnostico")
    def auto_diagnostico():
        return render_template("auto_diagnostico.html")

    @app.route("/guia-verificacion")
    def guia_verificacion():
        return render_template("guia_verificacion.html")

    # Rutas para modulos
    @app.route("/inventario")
    def modulo_inventario():
        return render_template("modules/inventario.html")

    @app.route("/requisiciones")
    def modulo_requisiciones():
        return render_template("modules/captura_requisiciones.html")

    @app.route("/compras")
    def modulo_compras():
        return render_template("modules/compras.html")

    @app.route("/proveedores")
    def modulo_proveedores():
        return render_template("modules/proveedores.html")

    @app.route("/reportes")
    def modulo_reportes():
        return render_template("modules/reportes.html")

    @app.route("/reportes/avanzados")
    def reportes_avanzado():
        return render_template("modules/reportes_mejorado.html")

    @app.route("/usuarios")
    def modulo_usuarios():
        return render_template("modules/usuarios.html")

    @app.route("/permisos")
    def modulo_permisos():
        return render_template("modules/permisos-mejorado.html")

    @app.route("/configuracion")
    def modulo_configuracion():
        return render_template("modules/configuracion.html")

    @app.route("/ia")
    def modulo_ia():
        return render_template("modules/ia.html")

    @app.route("/alertas")
    def modulo_alertas():
        return render_template("modules/alertas_recomendaciones.html")

    print("[OK] Rutas raiz registradas")

    # Registrar manejadores de errores
    register_error_handlers(app)

    # Inicializar servicios
    with app.app_context():
        # Crear tablas si no existen
        # NOTA: create_all() no actualiza tablas existentes, solo crea las que faltan
        # Si hay cambios de esquema, necesitas eliminar la base de datos manualmente
        db.create_all()

        # Inicializar datos base si es necesario
        try:
            from database.init_data import init_db_data

            init_db_data(app)
        except Exception:
            pass

        # Inicializar servicio de inventario
        try:
            InventarioService.initialize()
        except Exception:
            pass

    @app.before_request
    def before_request():
        g.usuario_id = None
        g.usuario_nombre = None

    @app.after_request
    def after_request(response):
        return response

    return app


# Crear aplicacion para desarrollo
app = create_app()

if __name__ == "__main__":
    app.run(
        host=app.config.get("HOST", "0.0.0.0"),
        port=app.config.get("PORT", 5000),
        debug=False,  # Disabled to prevent Werkzeug restart issues
    )
