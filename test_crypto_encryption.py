"""
Script de prueba para cifrado AES-256 (TAREA 5)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.services.crypto_service import CryptoService
import json


def test_cifrado_basico():
    """Prueba cifrado y descifrado básico"""
    print("\n[1/5] Prueba: Cifrado Básico")
    print("-" * 60)

    # Datos de prueba
    datos_originales = [
        ("1234-5678-9012-3456", "Número de cuenta"),
        ("FAC-2026-0001", "Número de factura"),
        ("/uploads/evidencias/oc_001.pdf", "Ruta de archivo"),
        ("sk_live_abc123xyz789", "Token API"),
    ]

    for dato, descripcion in datos_originales:
        try:
            # Cifrar
            cifrado = CryptoService.cifrar(dato)

            # Descifrar
            descifrado = CryptoService.descifrar(cifrado)

            # Verificar
            if descifrado == dato:
                print(f"  ✓ {descripcion}")
                print(f"    Original:   {dato}")
                print(f"    Cifrado:    {cifrado[:40]}...")
                print(f"    Descifrado: {descifrado}")
            else:
                print(f"  ✗ {descripcion} - FALLO en descifrado")
                return False
        except Exception as e:
            print(f"  ✗ {descripcion} - ERROR: {str(e)}")
            return False

    return True


def test_metodos_especificos():
    """Prueba métodos específicos para cada tipo de dato"""
    print("\n[2/5] Prueba: Métodos Específicos")
    print("-" * 60)

    pruebas = [
        ("cifrar_numero_cuenta", "0987654321", "Número Cuenta"),
        ("cifrar_numero_factura", "INV-2026-001", "Número Factura"),
        ("cifrar_ruta_archivo", "/data/files/doc.pdf", "Ruta Archivo"),
        ("cifrar_token_api", "token_secret_xyz", "Token API"),
    ]

    for metodo_cifrado, dato, descripcion in pruebas:
        try:
            # Cifrar
            metodo_c = getattr(CryptoService, metodo_cifrado)
            cifrado = metodo_c(dato)

            # Descifrar
            metodo_d = metodo_cifrado.replace("cifrar", "descifrar")
            metodo_descifrado = getattr(CryptoService, metodo_d)
            descifrado = metodo_descifrado(cifrado)

            if descifrado == dato:
                print(f"  ✓ {descripcion}: CORRECTO")
            else:
                print(f"  ✗ {descripcion}: FALLO")
                return False
        except Exception as e:
            print(f"  ✗ {descripcion}: ERROR - {str(e)}")
            return False

    return True


def test_deteccion_cifrado():
    """Prueba detección de datos cifrados"""
    print("\n[3/5] Prueba: Detección de Cifrado")
    print("-" * 60)

    # Datos sin cifrar
    sin_cifrar = "1234-5678"
    print(f"  Dato sin cifrar: '{sin_cifrar}'")
    print(
        f"  Es cifrado: {CryptoService.es_dato_cifrado(sin_cifrar)} (esperado: False)"
    )

    # Datos cifrados
    con_cifrar = CryptoService.cifrar("1234-5678")
    print(f"\n  Dato cifrado: '{con_cifrar[:40]}...'")
    print(f"  Es cifrado: {CryptoService.es_dato_cifrado(con_cifrar)} (esperado: True)")

    return True


def test_valores_nulos():
    """Prueba manejo de valores nulos"""
    print("\n[4/5] Prueba: Valores Nulos")
    print("-" * 60)

    casos = [
        (None, "None"),
        ("", "String vacío"),
    ]

    for valor, descripcion in casos:
        try:
            cifrado = CryptoService.cifrar(valor)
            descifrado = CryptoService.descifrar(cifrado)
            print(f"  ✓ {descripcion}: Manejo correcto")
        except Exception as e:
            print(f"  ✗ {descripcion}: ERROR - {str(e)}")
            return False

    return True


def test_integridad_datos():
    """Prueba integridad y seguridad"""
    print("\n[5/5] Prueba: Integridad y Seguridad")
    print("-" * 60)

    # Datos originales
    numero_cuenta = "1234-5678-9012-3456"

    # Cifrar dos veces el mismo dato
    cifrado1 = CryptoService.cifrar(numero_cuenta)
    cifrado2 = CryptoService.cifrar(numero_cuenta)

    print(f"  Original:  {numero_cuenta}")
    print(f"  Cifrado 1: {cifrado1[:40]}...")
    print(f"  Cifrado 2: {cifrado2[:40]}...")

    # Los cifrados deberían ser diferentes (cada encriptación es única)
    if cifrado1 != cifrado2:
        print(f"  ✓ Encriptación con variación (segura)")
    else:
        print(f"  ℹ  Encriptación determinística")

    # Ambos deben descifrar al mismo valor
    desc1 = CryptoService.descifrar(cifrado1)
    desc2 = CryptoService.descifrar(cifrado2)

    if desc1 == desc2 == numero_cuenta:
        print(f"  ✓ Integridad de datos verificada")
        return True
    else:
        print(f"  ✗ Error en integridad de datos")
        return False


def main():
    """Ejecuta todas las pruebas"""
    print("=" * 60)
    print("PRUEBAS DE CIFRADO AES-256 (TAREA 5)")
    print("=" * 60)

    # Verificar dependencias
    try:
        from cryptography import __version__

        print(f"\n✓ cryptography {__version__} instalado")
    except ImportError:
        print("\n✗ ERROR: cryptography no está instalado")
        print("  Instálalo con: pip install cryptography")
        return False

    # Ejecutar pruebas
    pruebas = [
        ("Cifrado Básico", test_cifrado_basico),
        ("Métodos Específicos", test_metodos_especificos),
        ("Detección de Cifrado", test_deteccion_cifrado),
        ("Valores Nulos", test_valores_nulos),
        ("Integridad de Datos", test_integridad_datos),
    ]

    resultados = {}
    for nombre, prueba_func in pruebas:
        try:
            resultado = prueba_func()
            resultados[nombre] = "✓ PASADA" if resultado else "✗ FALLIDA"
        except Exception as e:
            print(f"\n  ✗ ERROR: {str(e)}")
            resultados[nombre] = "✗ ERROR"

    # Resumen
    print("\n" + "=" * 60)
    print("RESUMEN DE PRUEBAS")
    print("=" * 60)

    for nombre, resultado in resultados.items():
        print(f"  {resultado}: {nombre}")

    pasadas = sum(1 for r in resultados.values() if "✓" in r)
    total = len(resultados)

    print(f"\nTotal: {pasadas}/{total} pruebas pasadas")

    if pasadas == total:
        print("\n✓ TODAS LAS PRUEBAS PASADAS")
        print("\nPróximos pasos:")
        print("  1. Instalar cryptography si aún no está: pip install cryptography")
        print("  2. Ejecutar migración: python migrate_encryption_data.py")
        print("  3. Integrar CryptoService en modelos")
        print("  4. Crear endpoints de desencriptación")
        return True
    else:
        print(f"\n✗ {total - pasadas} prueba(s) fallaron")
        return False


if __name__ == "__main__":
    éxito = main()
    import sys

    sys.exit(0 if éxito else 1)
