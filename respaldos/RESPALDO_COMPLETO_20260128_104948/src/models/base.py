"""
Modelos SQLAlchemy - Base
Almacén PINFRA v2.0 - Performance Optimized
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps
from sqlalchemy import event

db = SQLAlchemy()


class BaseModel(db.Model):
    """
    Modelo base con timestamps y optimizaciones de performance.
    
    Proporciona campos comunes de auditoría (creado_en, actualizado_en)
    y métodos utilitarios para operaciones CRUD.
    """
    __abstract__ = True
    
    id = db.Column(db.Integer, primary_key=True)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    actualizado_en = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    @classmethod
    def find_by_id(cls, id):
        """Buscar registro por ID con optimización"""
        return cls.query.get_or_404(id)
    
    @classmethod
    def find_all_paginated(cls, page=1, per_page=20, **filters):
        """
        Obtener todos los registros con paginación
        Returns: (items, total, has_next)
        """
        query = cls.query
        
        # Aplicar filtros
        for key, value in filters.items():
            if hasattr(cls, key):
                query = query.filter(getattr(cls, key) == value)
        
        # Paginación eficiente
        total = query.count()
        offset = (page - 1) * per_page
        items = query.offset(offset).limit(per_page).all()
        has_next = (offset + per_page) < total
        
        return items, total, has_next
    
    @classmethod
    def bulk_create(cls, records):
        """Crear múltiples registros eficientemente"""
        try:
            db.session.bulk_insert_mappings(cls, records)
            db.session.commit()
            return records
        except Exception as e:
            print(f"Error en bulk create: {e}")
            for record in records:
                db.session.add(record)
            db.session.commit()
            return records
    
    def to_dict(self):
        """Convertir modelo a diccionario"""
        return {
            'id': self.id,
            'creado_en': self.creado_en.isoformat() if self.creado_en else None,
            'actualizado_en': self.actualizado_en.isoformat() if self.actualizado_en else None
        }
    
    def save(self):
        """Guardar instancia del modelo"""
        db.session.add(self)
        db.session.commit()
        return self
    
    def delete(self):
        """Eliminar instancia del modelo"""
        db.session.delete(self)
        db.session.commit()
    
    def __repr__(self):
        return f"<{self.__class__.__name__} {self.id}>"


def cached_property(timeout=3600, cache_type='query_results'):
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
                
                if hasattr(self, 'id'):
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
