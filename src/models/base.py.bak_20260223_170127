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
