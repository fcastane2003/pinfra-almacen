"""

Modelos SQLAlchemy - Base

Almacén PINFRA v2.0 - Performance Optimized

"""

from flask_sqlalchemy import SQLAlchemy

from datetime import datetime

from functools import wraps

from sqlalchemy import event

"""
Base de modelos y db para SQLAlchemy
"""

from flask_sqlalchemy import SQLAlchemy

# Instancia global de db

db = SQLAlchemy()


class BaseModel(object):
    __abstract__ = True
    # Hereda de db.Model en la declaración de cada modelo concreto
    # Si quieres que todos hereden de BaseModel y db.Model:
    # class MiModelo(BaseModel, db.Model):
    #     ...
    __abstract__ = True

    # Puedes agregar métodos utilitarios comunes aquí
    def save(self):
        db.session.add(self)
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()

        db.session.add(self)

        db.session.commit()

        return self

    def delete(self):
        """Eliminar instancia del modelo"""

        db.session.delete(self)

        db.session.commit()

    def __repr__(self):

        return f"<{self.__class__.__name__} {self.id}>"


def cached_property(timeout=3600, cache_type="query_results"):
    """

    Decorador para propiedades cacheadas



    Uso:

        @cached_property(timeout=1800, cache_type='user_data')

        def propiedad_costosa(self):

            return algún_cálculo_costoso()

    """

    def decorator(func):

        @wraps(func)
        def wrapper(self, *args, **kwargs):

            try:

                from src.services.cache_service import get_cache_service

                if hasattr(self, "id"):

                    cache_key = f"{self.__class__.__name__}:{self.id}:{func.__name__}"

                    cache_service = get_cache_service()

                    if cache_service and cache_service.enabled:

                        cached_value = cache_service.get(cache_key)

                        if cached_value is not None:

                            return cached_value

                        value = func(self, *args, **kwargs)

                        cache_service.set(cache_key, value, timeout, cache_type)

                        return value

            except Exception:

                pass

            return func(self, *args, **kwargs)

        return wrapper

    return decorator
