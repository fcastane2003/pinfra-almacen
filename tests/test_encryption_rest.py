"""
Tests para Encryption at Rest y Backup Service
Propósito: Validar encriptación de datos, rotación de claves, y backups encriptados
"""

import pytest
import json
import os
from datetime import datetime, timedelta
from pathlib import Path

from src.services.encryption_at_rest import (
    EncryptionAtRestService,
    EncryptionKeyManager,
    EncryptionAlgorithm,
    KeyRotationPolicy,
)
from src.services.backup_service import (
    BackupService,
    BackupType,
    BackupStatus,
    inicializar_backup_service,
)


# ============================================================================
# FIXTURES
# ============================================================================


@pytest.fixture
def encryption_service():
    """Fixture para servicio de encriptación"""
    return EncryptionAtRestService()


@pytest.fixture
def key_manager():
    """Fixture para gestor de claves"""
    return EncryptionKeyManager()


@pytest.fixture
def backup_service(encryption_service):
    """Fixture para servicio de backup"""
    backup_dir = Path("./test_backups")
    backup_dir.mkdir(exist_ok=True)
    service = BackupService(
        backup_dir=str(backup_dir), encryption_service=encryption_service
    )
    yield service
    # Cleanup
    import shutil

    if backup_dir.exists():
        shutil.rmtree(backup_dir)


# ============================================================================
# TESTS: KEY MANAGEMENT
# ============================================================================


class TestKeyManager:
    """Tests para EncryptionKeyManager"""

    def test_key_manager_initialization(self, key_manager):
        """Verifica que el gestor de claves se inicializa correctamente"""
        assert key_manager.clave_maestra is not None
        assert len(key_manager.claves_activas) > 0

    def test_obtener_clave_activa(self, key_manager):
        """Verifica obtención de clave activa"""
        key_id, clave = key_manager.obtener_clave_activa()
        assert key_id is not None
        assert clave is not None
        assert len(clave) > 0

    def test_rotar_clave(self, key_manager):
        """Verifica rotación de claves"""
        clave_vieja_id, _ = key_manager.obtener_clave_activa()
        new_key_id = key_manager.rotar_clave()

        assert new_key_id != clave_vieja_id
        clave_nueva_id, _ = key_manager.obtener_clave_activa()
        assert clave_nueva_id == new_key_id

    def test_historial_rotaciones(self, key_manager):
        """Verifica historial de rotaciones"""
        key_manager.rotar_clave()
        key_manager.rotar_clave()

        historial = key_manager.obtener_historial_rotaciones()
        assert len(historial) >= 2
        assert all("key_id" in h and "timestamp" in h for h in historial)

    def test_derivacion_clave_consistente(self, key_manager):
        """Verifica que derivación de clave es consistente"""
        clave1 = key_manager._derivar_clave(key_manager.clave_maestra)
        clave2 = key_manager._derivar_clave(key_manager.clave_maestra)

        assert clave1 == clave2


# ============================================================================
# TESTS: ENCRYPTION SERVICE
# ============================================================================


class TestEncryptionAtRestService:
    """Tests para EncryptionAtRestService"""

    def test_encription_service_initialization(self, encryption_service):
        """Verifica inicialización del servicio"""
        assert encryption_service is not None
        assert len(encryption_service.campos_encriptables) > 0
        assert (
            encryption_service.politica_rotacion == KeyRotationPolicy.TRIMESTRAL.value
        )

    def test_encriptar_campo(self, encryption_service):
        """Verifica encriptación de campo"""
        texto_original = "datos_sensibles_123"
        resultado = encryption_service.encriptar_campo(texto_original)

        assert resultado["encriptado"] is True
        assert resultado["valor"] is not None
        assert resultado["key_id"] is not None
        assert resultado["algoritmo"] == EncryptionAlgorithm.FERNET.value

    def test_desencriptar_campo(self, encryption_service):
        """Verifica desencriptación de campo"""
        texto_original = "datos_sensibles_456"
        encriptado = encryption_service.encriptar_campo(texto_original)

        desencriptado = encryption_service.desencriptar_campo(
            encriptado["valor"], encriptado["key_id"]
        )

        assert desencriptado["desencriptado"] is True
        assert desencriptado["valor"] == texto_original

    def test_encriptacion_desencriptacion_round_trip(self, encryption_service):
        """Verifica ciclo completo de encriptación"""
        datos_prueba = [
            "email@example.com",
            "+573001234567",
            "CC-1234567890",
            "Firma Digital ABC",
        ]

        for dato in datos_prueba:
            encriptado = encryption_service.encriptar_campo(dato)
            desencriptado = encryption_service.desencriptar_campo(
                encriptado["valor"], encriptado["key_id"]
            )

            assert desencriptado["valor"] == dato

    def test_encriptar_registro_completo(self, encryption_service):
        """Verifica encriptación de registro completo"""
        registro = {
            "id": 1,
            "nombre": "Juan Pérez",
            "email": "juan@example.com",
            "telefono": "+573001234567",
            "cedula": "CC-1234567890",
        }

        resultado = encryption_service.encriptar_registro("usuarios", registro)

        assert resultado["registro_encriptado"] is True
        assert "email_encrypted" in resultado["registro"]
        assert "email_key_id" in resultado["registro"]
        assert resultado["tabla"] == "usuarios"

    def test_desencriptar_registro_completo(self, encryption_service):
        """Verifica desencriptación de registro completo"""
        registro_original = {
            "id": 1,
            "nombre": "María García",
            "email": "maria@example.com",
            "telefono": "+573009876543",
        }

        # Encriptar
        encriptado = encryption_service.encriptar_registro(
            "usuarios", registro_original
        )

        # Desencriptar
        desencriptado = encryption_service.desencriptar_registro(
            "usuarios", encriptado["registro"]
        )

        assert desencriptado["registro_desencriptado"] is True
        assert desencriptado["registro"]["email"] == registro_original["email"]
        assert desencriptado["registro"]["telefono"] == registro_original["telefono"]

    def test_rotacion_claves_automática(self, encryption_service):
        """Verifica rotación automática de claves"""
        resultado = encryption_service.rotar_claves()

        # Primera rotación debe estar lista
        assert resultado["rotacion_exitosa"] is False  # Porque no han pasado trimestre
        assert resultado["razon"] == "Rotación no requerida aún"

    def test_obtener_estado_servicio(self, encryption_service):
        """Verifica obtención de estado del servicio"""
        estado = encryption_service.obtener_estado()

        assert estado["estado"] == "activo"
        assert estado["algoritmo"] == EncryptionAlgorithm.FERNET.value
        assert estado["key_id_activa"] is not None
        assert estado["politica_rotacion_dias"] == KeyRotationPolicy.TRIMESTRAL.value
        assert "estadisticas" in estado

    def test_validar_integridad_encriptacion(self, encryption_service):
        """Verifica validación de integridad"""
        resultado = encryption_service.validar_integridad_encriptacion()

        assert resultado["validacion_exitosa"] is True
        assert resultado["mensaje"] == "Encriptación funcionando correctamente"

    def test_estadisticas_encriptacion(self, encryption_service):
        """Verifica estadísticas del servicio"""
        # Realizar operaciones
        encryption_service.encriptar_campo("test1")
        encryption_service.encriptar_campo("test2")

        stats = encryption_service.obtener_estadisticas()

        assert stats["campos_encriptados"] >= 2
        assert stats["campos_desencriptados"] >= 0


# ============================================================================
# TESTS: BACKUP SERVICE
# ============================================================================


class TestBackupService:
    """Tests para BackupService"""

    def test_backup_service_initialization(self, backup_service):
        """Verifica inicialización del servicio de backup"""
        assert backup_service is not None
        assert backup_service.backup_dir.exists()

    def test_crear_backup_sin_encriptacion(self, backup_service):
        """Verifica creación de backup sin encriptación"""
        datos = {"usuarios": [{"id": 1, "nombre": "Juan"}], "total": 1}

        resultado = backup_service.crear_backup(
            "backup_prueba", datos, tipo=BackupType.COMPLETO, encriptar=False
        )

        assert resultado["backup_exitoso"] is True
        assert resultado["backup_id"] is not None
        assert resultado["metadata"]["estado"] == BackupStatus.COMPLETADO.value
        assert resultado["metadata"]["encriptado"] is False

    def test_crear_backup_con_encriptacion(self, backup_service):
        """Verifica creación de backup con encriptación"""
        datos = {"productos": [{"id": 1, "nombre": "Producto A"}]}

        resultado = backup_service.crear_backup(
            "backup_encriptado", datos, tipo=BackupType.COMPLETO, encriptar=True
        )

        assert resultado["backup_exitoso"] is True
        assert resultado["metadata"]["encriptado"] is True
        assert resultado["metadata"]["key_id_encriptacion"] is not None

    def test_restaurar_backup_sin_encriptacion(self, backup_service):
        """Verifica restauración de backup sin encriptación"""
        datos_originales = {"datos": [1, 2, 3, 4, 5]}

        # Crear backup
        resultado_backup = backup_service.crear_backup(
            "backup_restaurar", datos_originales, encriptar=False
        )
        backup_id = resultado_backup["backup_id"]

        # Restaurar backup
        resultado_restauracion = backup_service.restaurar_backup(backup_id)

        assert resultado_restauracion["restauracion_exitosa"] is True
        assert resultado_restauracion["datos"] == datos_originales

    def test_restaurar_backup_con_encriptacion(self, backup_service):
        """Verifica restauración de backup con encriptación"""
        datos_originales = {"usuario": {"email": "test@example.com", "rol": "admin"}}

        # Crear backup encriptado
        resultado_backup = backup_service.crear_backup(
            "backup_encriptado_restaurar", datos_originales, encriptar=True
        )
        backup_id = resultado_backup["backup_id"]

        # Restaurar
        resultado_restauracion = backup_service.restaurar_backup(backup_id)

        assert resultado_restauracion["restauracion_exitosa"] is True
        assert resultado_restauracion["datos"]["usuario"]["email"] == "test@example.com"

    def test_compresion_reduce_tamanio(self, backup_service):
        """Verifica que compresión reduce el tamaño del backup"""
        # Datos repetitivos comprimen bien
        datos = {"registros": [{"id": i, "valor": "x" * 100} for i in range(100)]}

        resultado = backup_service.crear_backup(
            "backup_compresion", datos, encriptar=False
        )
        metadata = resultado["metadata"]

        # Ratio debe ser < 100 (compresión exitosa)
        assert metadata["compresion_ratio"] < 100
        assert metadata["tamanio_comprimido_bytes"] < metadata["tamanio_original_bytes"]

    def test_validar_integridad_backup(self, backup_service):
        """Verifica validación de integridad de backup"""
        datos = {"test": "integridad"}

        resultado_backup = backup_service.crear_backup(
            "backup_integridad", datos, encriptar=False
        )
        backup_id = resultado_backup["backup_id"]

        resultado_validacion = backup_service.validar_integridad_backup(backup_id)

        assert resultado_validacion["validacion_exitosa"] is True
        assert resultado_validacion["estado"] == "íntegro"

    def test_listar_backups(self, backup_service):
        """Verifica listado de backups"""
        # Crear varios backups
        for i in range(3):
            backup_service.crear_backup(f"backup_{i}", {"data": i})

        resultado = backup_service.listar_backups()

        assert resultado["total_backups"] >= 3
        assert len(resultado["backups"]) <= 10

    def test_eliminar_backup(self, backup_service):
        """Verifica eliminación (soft delete) de backup"""
        resultado_backup = backup_service.crear_backup(
            "backup_eliminar", {"datos": "test"}
        )
        backup_id = resultado_backup["backup_id"]

        resultado_eliminacion = backup_service.eliminar_backup(backup_id)

        assert resultado_eliminacion["eliminacion_exitosa"] is True

    def test_obtener_estado_backup_service(self, backup_service):
        """Verifica obtención de estado del servicio"""
        # Crear un backup
        backup_service.crear_backup("backup_estado", {"test": "estado"})

        estado = backup_service.obtener_estado()

        assert estado["estado"] == "activo"
        assert estado["total_backups"] >= 1
        assert "estadisticas" in estado
        assert estado["estadisticas"]["backups_creados"] >= 1

    def test_backup_diferentes_tipos(self, backup_service):
        """Verifica creación de diferentes tipos de backup"""
        datos = {"test": "tipos"}

        for tipo in BackupType:
            resultado = backup_service.crear_backup(
                f"backup_{tipo.value}", datos, tipo=tipo
            )

            assert resultado["backup_exitoso"] is True
            assert tipo.value in resultado["backup_id"]

    def test_encriptacion_asimetria_clave(self, backup_service):
        """Verifica que backup encriptado no puede desencriptarse sin clave"""
        datos = {"secreto": "informacion_confidencial"}

        # Crear backup encriptado
        resultado = backup_service.crear_backup("backup_seguro", datos, encriptar=True)
        backup_id = resultado["backup_id"]

        # Intentar desencriptar sin clave debería fallar
        # (simulado eliminando el servicio de encriptación)
        backup_sin_encryption = BackupService(encryption_service=None)
        resultado_fallido = backup_sin_encryption.restaurar_backup(backup_id)

        # Debe fallar porque no hay servicio de encriptación
        assert resultado_fallido["restauracion_exitosa"] is False


# ============================================================================
# INTEGRATION TESTS
# ============================================================================


class TestEncryptionBackupIntegration:
    """Tests de integración entre Encryption y Backup"""

    def test_flujo_completo_backup_encriptado_rotacion(
        self, encryption_service, backup_service
    ):
        """Verifica flujo completo: backup encriptado y rotación de claves"""
        datos_originales = {"usuarios": [{"email": "test@test.com"}]}

        # 1. Crear backup encriptado
        resultado_backup = backup_service.crear_backup(
            "backup_completo", datos_originales, encriptar=True
        )
        backup_id = resultado_backup["backup_id"]
        key_id_original = resultado_backup["metadata"]["key_id_encriptacion"]

        # 2. Rotar clave
        encryption_service.rotar_claves()

        # 3. Restaurar backup con clave antigua
        resultado_restauracion = backup_service.restaurar_backup(backup_id)

        assert resultado_restauracion["restauracion_exitosa"] is True
        assert resultado_restauracion["datos"] == datos_originales

    def test_multiple_backups_diferentes_claves(self, backup_service):
        """Verifica múltiples backups con diferentes claves"""
        backups = []

        for i in range(3):
            datos = {"iteration": i, "data": f"backup_{i}"}
            resultado = backup_service.crear_backup(
                f"backup_multi_{i}", datos, encriptar=True
            )
            backups.append((resultado["backup_id"], datos))

        # Restaurar todos
        for backup_id, datos_esperados in backups:
            resultado = backup_service.restaurar_backup(backup_id)
            assert resultado["restauracion_exitosa"] is True
            assert resultado["datos"]["iteration"] == datos_esperados["iteration"]
