"""
Script de migración de cifrado AES-256 (TAREA 5)
Cifra datos sensibles existentes en la base de datos:
- Proveedor.cuenta_bancaria
"""

import os
import sys
from datetime import datetime

# Agregar ruta del proyecto
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from src.models.compras import Proveedor
from src.services.crypto_service import CryptoService


def migrate_proveedores():
    """Cifra números de cuenta de proveedores"""
    print("\n[1/1] Migrando Cuentas Bancarias de PROVEEDORES")
    print("-" * 60)

    try:
        proveedores = Proveedor.query.all()
        cifrados = 0
        saltados = 0
        errores = 0

        for proveedor in proveedores:
            # El modelo usa cuenta_bancaria, no numero_cuenta
            if not hasattr(proveedor, "cuenta_bancaria"):
                print(f"  ! Proveedor {proveedor.id}: No tiene campo cuenta_bancaria")
                saltados += 1
                continue

            if not proveedor.cuenta_bancaria:
                saltados += 1
                continue

            # Verificar si ya está cifrado
            if CryptoService.es_dato_cifrado(proveedor.cuenta_bancaria):
                print(
                    f"  ✓ Proveedor {proveedor.id} ({proveedor.nombre}): ya cifrado (saltado)"
                )
                saltados += 1
                continue

            try:
                # Cifrar número de cuenta
                numero_original = proveedor.cuenta_bancaria
                proveedor.cuenta_bancaria = CryptoService.cifrar_numero_cuenta(
                    numero_original
                )
                db.session.commit()

                print(f"  ✓ Proveedor {proveedor.id} ({proveedor.nombre}): Cifrado")
                cifrados += 1
            except Exception as e:
                print(f"  ✗ Proveedor {proveedor.id}: Error - {str(e)}")
                db.session.rollback()
                errores += 1

        print(
            f"\n  Resumen: {cifrados} cifrados, {saltados} saltados, {errores} errores"
        )
        return errores == 0

    except Exception as e:
        print(f"  ✗ ERROR en migración de proveedores: {str(e)}")
        import traceback

        traceback.print_exc()
        return False


def verificar_cifrado():
    """Verifica que el cifrado funciona correctamente"""
    print("\n[VERIFICACIÓN] Probando cifrado y descifrado")
    print("-" * 60)

    try:
        # Prueba básica
        numero_test = "1234-5678-9012-3456"
        cifrado = CryptoService.cifrar_numero_cuenta(numero_test)
        descifrado = CryptoService.descifrar_numero_cuenta(cifrado)

        if descifrado == numero_test:
            print(f"  ✓ Cifrado AES-256: VERIFICADO")
            return True
        else:
            print(f"  ✗ Error en cifrado/descifrado")
            return False

    except Exception as e:
        print(f"  ✗ ERROR en verificación: {str(e)}")
        import traceback

        traceback.print_exc()
        return False


def main():
    """Ejecuta la migración completa"""
    print("=" * 60)
    print("MIGRACIÓN DE CIFRADO AES-256 (TAREA 5)")
    print("=" * 60)

    # Verificar que cryptography está instalado
    try:
        from cryptography import __version__

        print(f"\n✓ cryptography {__version__} disponible")
    except ImportError:
        print("\n✗ ERROR: cryptography no está instalado")
        print("  Instálalo con: pip install cryptography")
        return False

    # Crear contexto de aplicación
    app = create_app()
    with app.app_context():
        try:
            # Ejecutar migraciones
            resultado1 = migrate_proveedores()
            resultado2 = verificar_cifrado()

            # Resumen final
            print("\n" + "=" * 60)
            print("RESUMEN DE MIGRACIÓN")
            print("=" * 60)

            if resultado1 and resultado2:
                print("\n✓ MIGRACIÓN COMPLETADA EXITOSAMENTE")
                print("\nSiguientes pasos:")
                print("  1. Crear endpoints para desencriptación")
                print("  2. Implementar validación de integridad")
                print("  3. Registrar en auditoría")
                print("  4. Continuar con TAREA 6 (Auditoría)")
                return True
            else:
                print("\n✗ La migración encontró problemas")
                return False

        except Exception as e:
            print(f"\n✗ ERROR CRÍTICO: {str(e)}")
            import traceback

            traceback.print_exc()
            return False


if __name__ == "__main__":
    éxito = main()
    sys.exit(0 if éxito else 1)


def migrate_proveedores():
    """Cifra números de cuenta de proveedores"""
    print("\n[1/1] Migrando Cuentas Bancarias de PROVEEDORES")
    print("-" * 60)

    try:
        proveedores = Proveedor.query.all()
        cifrados = 0
        saltados = 0
        errores = 0

        for proveedor in proveedores:
            # El modelo usa cuenta_bancaria, no numero_cuenta
            if not hasattr(proveedor, "cuenta_bancaria"):
                print(f"  ! Proveedor {proveedor.id}: No tiene campo cuenta_bancaria")
                saltados += 1
                continue

            if not proveedor.cuenta_bancaria:
                saltados += 1
                continue

            # Verificar si ya está cifrado
            if CryptoService.es_dato_cifrado(proveedor.cuenta_bancaria):
                print(
                    f"  ✓ Proveedor {proveedor.id} ({proveedor.nombre}): ya cifrado (saltado)"
                )
                saltados += 1
                continue

            try:
                # Cifrar número de cuenta
                numero_original = proveedor.cuenta_bancaria
                proveedor.cuenta_bancaria = CryptoService.cifrar_numero_cuenta(
                    numero_original
                )
                db.session.commit()

                print(f"  ✓ Proveedor {proveedor.id} ({proveedor.nombre}): Cifrado")
                cifrados += 1
            except Exception as e:
                print(f"  ✗ Proveedor {proveedor.id}: Error - {str(e)}")
                db.session.rollback()
                errores += 1

        print(
            f"\n  Resumen: {cifrados} cifrados, {saltados} saltados, {errores} errores"
        )
        return errores == 0

    except Exception as e:
        print(f"  ✗ ERROR en migración de proveedores: {str(e)}")
        import traceback

        traceback.print_exc()
        return False
    """Cifra rutas de archivos si existen en la base de datos"""
    print("\n[3/3] Migrando rutas de archivos...")
    print("-" * 60)

    try:
        # Buscar en ordenes de compra
        from src.models.compras import OrdenCompra

        ordenes = OrdenCompra.query.filter(OrdenCompra.archivo_evidencia != None).all()
        cifrados = 0
        errores = 0

        for orden in ordenes:
            try:
                if orden.archivo_evidencia and not CryptoService.es_dato_cifrado(
                    orden.archivo_evidencia
                ):
                    ruta_original = orden.archivo_evidencia
                    orden.archivo_evidencia = CryptoService.cifrar_ruta_archivo(
                        ruta_original
                    )
                    cifrados += 1
                    print(f"  ✓ Orden {orden.numero_oc}: Ruta cifrada")
            except Exception as e:
                errores += 1
                print(f"  ✗ Orden {orden.numero_oc}: ERROR - {str(e)}")

        db.session.commit()
        print(f"\n  Resultado: {cifrados} rutas cifradas, {errores} errores")
        return cifrados, errores

    except Exception as e:
        db.session.rollback()
        print(f"  ✗ Error en migración de rutas: {str(e)}")
        return 0, 0


def verificar_cifrado():
    """Verifica que los datos están cifrados correctamente"""
    print("\n[VERIFICACIÓN] Comprobando cifrado...")
    print("-" * 60)

    try:
        # Verificar un proveedor
        proveedor = Proveedor.query.first()
        if proveedor and proveedor.numero_cuenta:
            print(f"\n  Proveedor: {proveedor.nombre}")
            print(f"  Número cifrado (DB): {proveedor.numero_cuenta[:30]}...")
            descifrado = CryptoService.descifrar_numero_cuenta(proveedor.numero_cuenta)
            print(f"  Descifrado: {descifrado}")
            print(f"  ✓ Cifrado/Descifrado funcionando correctamente")
            return True
        else:
            print("  ℹ No hay proveedores con número de cuenta para verificar")
            return True
    except Exception as e:
        print(f"  ✗ Error en verificación: {str(e)}")
        return False


def main():
    """Ejecuta la migración completa"""
    print("\n" + "=" * 60)
    print("MIGRACIÓN: CIFRADO AES-256 (TAREA 5)")
    print("=" * 60)
    print(f"Iniciado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

    app = create_app()

    with app.app_context():
        try:
            # Validar que cryptography está instalado
            try:
                from cryptography import __version__

                print(f"\n✓ cryptography {__version__} detectado")
            except ImportError:
                print("\n✗ ERROR: cryptography no está instalado")
                print("  Instálalo con: pip install cryptography")
                return False

            total_cifrados = 0
            total_errores = 0

            # Ejecutar migraciones
            c1, e1 = migrate_proveedores()
            total_cifrados += c1
            total_errores += e1

            c2, e2 = migrate_facturas()
            total_cifrados += c2
            total_errores += e2

            c3, e3 = migrate_rutas_archivos()
            total_cifrados += c3
            total_errores += e3

            # Verificar
            verificacion = verificar_cifrado()

            # Resumen
            print("\n" + "=" * 60)
            print("RESUMEN DE MIGRACIÓN")
            print("=" * 60)
            print(f"Total cifrados: {total_cifrados}")
            print(f"Total errores: {total_errores}")
            print(f"Verificación: {'✓ PASADA' if verificacion else '✗ FALLIDA'}")

            if total_errores == 0 and verificacion:
                print(f"\n✓ MIGRACIÓN COMPLETADA EXITOSAMENTE")
                print(f"Finalizado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
                return True
            else:
                print(f"\n⚠ MIGRACIÓN PARCIAL - Revisar errores")
                return False

        except Exception as e:
            print(f"\n✗ ERROR CRÍTICO: {str(e)}")
            import traceback

            traceback.print_exc()
            return False


if __name__ == "__main__":
    éxito = main()
    sys.exit(0 if éxito else 1)
