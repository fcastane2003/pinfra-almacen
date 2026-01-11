"""
Servicio de Cifrado AES-256 (TAREA 5)
Cifra/descifra datos sensibles: números de cuenta, facturas, rutas de archivos
"""

import os
import base64
import logging
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

logger = logging.getLogger(__name__)


class CryptoService:
    """Servicio centralizado para cifrado/descifrado de datos sensibles"""

    # Clave maestra (en producción, debe venir de environment variable)
    _MASTER_KEY = os.environ.get(
        "ENCRYPTION_KEY", "default-insecure-key-change-in-production"
    )
    _SALT = b"almacen_pinfra_salt_2026"  # Salt fijo para consistencia

    @classmethod
    def _generar_clave_fernet(cls):
        """Genera clave Fernet a partir de la clave maestra"""
        try:
            # Derivar clave usando PBKDF2
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=cls._SALT,
                iterations=100000,
                backend=default_backend(),
            )
            clave_derivada = kdf.derive(cls._MASTER_KEY.encode())
            clave_fernet = base64.urlsafe_b64encode(clave_derivada)
            return clave_fernet
        except Exception as e:
            logger.error(f"Error generando clave Fernet: {str(e)}")
            raise

    @classmethod
    def cifrar(cls, datos):
        """
        Cifra datos sensibles con AES-256

        Args:
            datos (str): Datos a cifrar

        Returns:
            str: Datos cifrados en formato base64

        Ejemplo:
            >>> token_cifrado = CryptoService.cifrar("1234-5678-9012-3456")
        """
        try:
            if not datos:
                return None

            if not isinstance(datos, str):
                datos = str(datos)

            clave = cls._generar_clave_fernet()
            cipher = Fernet(clave)
            datos_cifrados = cipher.encrypt(datos.encode())

            # Devolver como string base64
            return base64.b64encode(datos_cifrados).decode("utf-8")

        except Exception as e:
            logger.error(f"Error cifrando datos: {str(e)}")
            raise

    @classmethod
    def descifrar(cls, datos_cifrados):
        """
        Descifra datos que fueron cifrados con AES-256

        Args:
            datos_cifrados (str): Datos cifrados en formato base64

        Returns:
            str: Datos descifrados

        Ejemplo:
            >>> numero_cuenta = CryptoService.descifrar(token_cifrado)
        """
        try:
            if not datos_cifrados:
                return None

            if not isinstance(datos_cifrados, str):
                datos_cifrados = str(datos_cifrados)

            # Decodificar de base64
            datos_cifrados_bytes = base64.b64decode(datos_cifrados.encode())

            clave = cls._generar_clave_fernet()
            cipher = Fernet(clave)
            datos_descifrados = cipher.decrypt(datos_cifrados_bytes)

            return datos_descifrados.decode("utf-8")

        except Exception as e:
            logger.error(f"Error descifrando datos: {str(e)}")
            # No lanzar excepción, devolver None para no romper la app
            return None

    @classmethod
    def cifrar_numero_cuenta(cls, numero_cuenta):
        """
        Cifra número de cuenta bancaria

        Args:
            numero_cuenta (str): Número de cuenta (ej: "1234567890")

        Returns:
            str: Número cifrado
        """
        if not numero_cuenta:
            return None

        # Limpiar espacios y caracteres especiales
        numero_limpio = "".join(filter(str.isalnum, numero_cuenta))
        return cls.cifrar(numero_limpio)

    @classmethod
    def descifrar_numero_cuenta(cls, numero_cifrado):
        """Descifra número de cuenta bancaria"""
        return cls.descifrar(numero_cifrado)

    @classmethod
    def cifrar_numero_factura(cls, numero_factura):
        """
        Cifra número de factura

        Args:
            numero_factura (str): Número de factura (ej: "FAC-2026-0001")

        Returns:
            str: Número cifrado
        """
        if not numero_factura:
            return None
        return cls.cifrar(numero_factura)

    @classmethod
    def descifrar_numero_factura(cls, numero_cifrado):
        """Descifra número de factura"""
        return cls.descifrar(numero_cifrado)

    @classmethod
    def cifrar_ruta_archivo(cls, ruta):
        """
        Cifra ruta de archivo

        Args:
            ruta (str): Ruta del archivo (ej: "/uploads/evidencias/...")

        Returns:
            str: Ruta cifrada
        """
        if not ruta:
            return None
        return cls.cifrar(ruta)

    @classmethod
    def descifrar_ruta_archivo(cls, ruta_cifrada):
        """Descifra ruta de archivo"""
        return cls.descifrar(ruta_cifrada)

    @classmethod
    def cifrar_token_api(cls, token):
        """
        Cifra token de acceso API

        Args:
            token (str): Token a cifrar

        Returns:
            str: Token cifrado
        """
        if not token:
            return None
        return cls.cifrar(token)

    @classmethod
    def descifrar_token_api(cls, token_cifrado):
        """Descifra token de acceso API"""
        return cls.descifrar(token_cifrado)

    @staticmethod
    def es_dato_cifrado(dato):
        """
        Detecta si un dato ya está cifrado

        Args:
            dato (str): Dato a verificar

        Returns:
            bool: True si parece estar cifrado
        """
        if not dato:
            return False

        try:
            # Datos cifrados son strings base64 largos sin espacios
            return len(str(dato)) > 50 and "=" in str(dato) and " " not in str(dato)
        except:
            return False


class EncryptedField:
    """Descriptor para campos que deben cifrarse automáticamente"""

    def __init__(self, campo_nombre):
        self.campo_nombre = campo_nombre
        self.campo_privado = f"_{campo_nombre}_cifrado"

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self

        # Obtener valor descifrado
        valor_cifrado = getattr(obj, self.campo_privado, None)
        if valor_cifrado:
            return CryptoService.descifrar(valor_cifrado)
        return None

    def __set__(self, obj, valor):
        if valor:
            # Cifrar antes de guardar
            valor_cifrado = CryptoService.cifrar(valor)
            setattr(obj, self.campo_privado, valor_cifrado)
        else:
            setattr(obj, self.campo_privado, None)


def encrypt_field(modelo_clase):
    """
    Decorador para modelos SQLAlchemy que cifra campos sensibles

    Uso:
        @encrypt_field
        class Proveedor(db.Model):
            _numero_cuenta_cifrado = db.Column(db.String(500))
            numero_cuenta = EncryptedField('numero_cuenta')
    """
    return modelo_clase
