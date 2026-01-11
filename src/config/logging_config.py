"""
Configuración de Logging
Almacén PINFRA v2.0
"""
import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime


def setup_logging(app=None):
    """Configurar logging para la aplicación"""
    
    # Si app es None, usar directorio actual
    if app is None:
        base_dir = os.getcwd()
    else:
        base_dir = os.path.dirname(app.root_path)
    
    log_dir = os.path.join(base_dir, 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # Configurar formato
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para archivo general
    general_handler = RotatingFileHandler(
        os.path.join(log_dir, 'app.log'),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    general_handler.setFormatter(formatter)
    general_handler.setLevel(logging.INFO)
    
    # Handler para errores
    error_handler = RotatingFileHandler(
        os.path.join(log_dir, 'errors.log'),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    
    # Handler seguro para consola (evita errores Unicode)
    class SafeStreamHandler(logging.StreamHandler):
        def emit(self, record):
            try:
                super().emit(record)
            except UnicodeEncodeError:
                # Fallback a ASCII
                msg = self.format(record)
                msg = msg.encode('ascii', 'replace').decode('ascii')
                stream = self.stream
                stream.write(msg + self.terminator)
                self.flush()
    
    # Handler para consola
    console_handler = SafeStreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.DEBUG if app and app.debug else logging.INFO)
    
    # Configurar logger raíz
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(general_handler)
    root_logger.addHandler(error_handler)
    root_logger.addHandler(console_handler)
    
    # Logger específico para SQLAlchemy
    sqlalchemy_logger = logging.getLogger('sqlalchemy.engine')
    sqlalchemy_logger.setLevel(logging.WARNING)
    sqlalchemy_logger.addHandler(general_handler)
    
    # Logger para la aplicación
    app_logger = logging.getLogger('almacen_pinfra')
    app_logger.setLevel(logging.INFO)
    
    if app:
        app.logger.info(f"Logging configurado. Logs en: {log_dir}")
    else:
        app_logger.info(f"Logging configurado. Logs en: {log_dir}")
    
    return app_logger