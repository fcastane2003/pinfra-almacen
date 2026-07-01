"""
Aplicación principal de Almacén PINFRA v2.0
Sistema de gestión de inventario y requisiciones
"""

import os
from flask import Flask, g, request, render_template
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

# Importaciones locales
from src.config import config
from src.models import db
from src.routes import (
    auth_bp, inventario_bp, requisiciones_bp, usuarios_bp,
    compras_bp, reportes_bp, configuracion_bp, modulos_bp,
    permisos_bp, proveedores_bp, alertas_bp, sistema_bp, ia_bp,
    proceso_compra_bp
)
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
        config_env = os.getenv('FLASK_ENV', 'development')

    # Aplicar configuración
    app.config.from_object(config[config_env])

    # Configurar logging centralizado
    logger = setup_logging(app)

    # Inicializar extensiones
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app)

    # Configurar límites de rate limiting
    print("Configurando rate limiter...")
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"]
    )
    print("Rate limiter configurado")

    # Registrar blueprints
    print("Registrando blueprints...")
    try:
        app.register_blueprint(auth_bp, url_prefix='/api/auth')
        print("  [OK] auth_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando auth_bp: {e}")
        
    try:
        app.register_blueprint(inventario_bp, url_prefix='/api/inventario')
        print("  [OK] inventario_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando inventario_bp: {e}")
        
    try:
        app.register_blueprint(requisiciones_bp, url_prefix='/api/requisiciones')
        print("  [OK] requisiciones_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando requisiciones_bp: {e}")
        
    try:
        app.register_blueprint(usuarios_bp, url_prefix='/api/usuarios')
        print("  [OK] usuarios_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando usuarios_bp: {e}")
        
    try:
        app.register_blueprint(compras_bp, url_prefix='/api/compras')
        print("  [OK] compras_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando compras_bp: {e}")
        
    try:
        app.register_blueprint(reportes_bp, url_prefix='/api/reportes')
        print("  [OK] reportes_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando reportes_bp: {e}")
        
    try:
        app.register_blueprint(configuracion_bp, url_prefix='/api/configuracion')
        print("  [OK] configuracion_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando configuracion_bp: {e}")
        
    try:
        app.register_blueprint(modulos_bp, url_prefix='/api/modulos')
        print("  [OK] modulos_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando modulos_bp: {e}")
        
    try:
        app.register_blueprint(permisos_bp, url_prefix='/api/permisos')
        print("  [OK] permisos_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando permisos_bp: {e}")
        
    try:
        app.register_blueprint(proveedores_bp, url_prefix='/api/proveedores')
        print("  [OK] proveedores_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando proveedores_bp: {e}")
        
    try:
        app.register_blueprint(alertas_bp, url_prefix='/api/alertas')
        print("  [OK] alertas_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando alertas_bp: {e}")
        
    try:
        app.register_blueprint(sistema_bp, url_prefix='/api/sistema')
        print("  [OK] sistema_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando sistema_bp: {e}")
        
    try:
        app.register_blueprint(ia_bp, url_prefix='/api/ia')
        print("  [OK] ia_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando ia_bp: {e}")

    try:
        app.register_blueprint(proceso_compra_bp, url_prefix='/api/proceso-compra')
        print("  [OK] proceso_compra_bp registrado")
    except Exception as e:
        print(f"  [ERR] Error registrando proceso_compra_bp: {e}")
        
    print("Blueprints registrados")

    # Registrar rutas raíz para templates HTML
    print("Registrando rutas raíz...")
    
    @app.route('/')
    def index():
        """Página principal - Login"""
        return render_template('login.html')
    
    @app.route('/login')
    def login():
        """Página de login"""
        return render_template('login.html')
    
    @app.route('/dashboard')
    def dashboard():
        """Dashboard principal"""
        return render_template('dashboard.html')
    
    @app.route('/diagnostico')
    def diagnostico():
        """Página de diagnóstico"""
        return render_template('diagnostico.html')
    
    @app.route('/auto-diagnostico')
    def auto_diagnostico():
        """Página de auto-diagnóstico"""
        return render_template('auto_diagnostico.html')
    
    @app.route('/guia-verificacion')
    def guia_verificacion():
        """Guía de verificación"""
        return render_template('guia_verificacion.html')
    
    # Rutas para módulos
    @app.route('/inventario')
    def modulo_inventario():
        """Página del módulo de inventario"""
        return render_template('modules/inventario.html')
    
    @app.route('/requisiciones')
    def modulo_requisiciones():
        """Página del módulo de requisiciones"""
        return render_template('modules/requisiciones.html')
    
    @app.route('/compras')
    def modulo_compras():
        """Página del módulo de compras"""
        return render_template('modules/compras.html')
    
    @app.route('/proveedores')
    def modulo_proveedores():
        """Página del módulo de proveedores"""
        return render_template('modules/proveedores.html')
    
    @app.route('/reportes')
    def modulo_reportes():
        """Página del módulo de reportes"""
        return render_template('modules/reportes.html')
    
    @app.route('/usuarios')
    def modulo_usuarios():
        """Página del módulo de usuarios"""
        return render_template('modules/usuarios.html')
    
    @app.route('/permisos')
    def modulo_permisos():
        """Página del módulo de permisos"""
        return render_template('modules/permisos-mejorado.html')
    
    @app.route('/configuracion')
    def modulo_configuracion():
        """Página del módulo de configuración"""
        return render_template('modules/configuracion.html')
    
    @app.route('/ia')
    def modulo_ia():
        """Página del módulo de IA"""
        return render_template('modules/ia.html')
    
    @app.route('/alertas')
    def modulo_alertas():
        """Página del módulo de alertas"""
        return render_template('modules/alertas_recomendaciones.html')
    
    print("Rutas raíz registradas")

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

if __name__ == '__main__':
    # Ejecutar aplicación en modo desarrollo
    app.run(
        host=app.config.get('HOST', '0.0.0.0'),
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', True)
    )
