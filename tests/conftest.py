# -*- coding: utf-8 -*-
"""
Configuración compartida para tests pytest
"""

import pytest
from app import create_app
from src.models.base import db
from src.utils.security import rate_limiter


@pytest.fixture
def app():
    """Crear app en modo testing"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(autouse=True)
def reset_rate_limiter(app):
    """Resetear rate limiter antes de cada test"""
    rate_limiter.reset()
    yield
    rate_limiter.reset()


@pytest.fixture
def client(app):
    """Cliente test para la app"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI runner para testing"""
    return app.test_cli_runner()
