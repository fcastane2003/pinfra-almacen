# Configuración de logging para Flask y scripts

import logging
import os
from logging.handlers import RotatingFileHandler


def setup_script_logging(log_dir=None):
    """Configura logging para scripts independientes."""
    if log_dir is None:
        base_dir = os.getcwd()
        log_dir = os.path.join(base_dir, "logs")
    os.makedirs(log_dir, exist_ok=True)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler = RotatingFileHandler(
        os.path.join(log_dir, "scripts.log"), maxBytes=5 * 1024 * 1024, backupCount=3
    )
    handler.setFormatter(formatter)
    handler.setLevel(logging.INFO)
    logger = logging.getLogger("scripts")
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    return logger
