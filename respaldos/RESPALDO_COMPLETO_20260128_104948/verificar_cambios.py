#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificar que los cambios se aplicaron correctamente
"""

from src.models import db, Requisicion


def verificar_cambios():
    """Verifica que todos los cambios se hayan aplicado"""

    # Obtener todas las requisiciones
    requisiciones = Requisicion.query.order_by(Requisicion.id).all()

    print("VERIFICACION: Total requisiciones en BD = " + str(len(requisiciones)))
    print("\nPrimeras 10 requisiciones:")
    print("-" * 80)
    print("ID | Numero | Fecha | Solicitante")
    print("-" * 80)

    for req in requisiciones[:10]:
        solicitante_nombre = req.solicitante.nombre if req.solicitante else "N/A"
        print(
            ""
            + str(req.id).rjust(2)
            + " | "
            + req.numero
            + " | "
            + str(req.fecha_solicitud)[:10]
            + " | "
            + solicitante_nombre[:30]
        )

    print("\nUltimas 5 requisiciones (IDs 125-129):")
    print("-" * 80)
    print("ID | Numero | Fecha | Solicitante")
    print("-" * 80)

    for req in requisiciones[-5:]:
        solicitante_nombre = req.solicitante.nombre if req.solicitante else "N/A"
        print(
            ""
            + str(req.id).rjust(2)
            + " | "
            + req.numero
            + " | "
            + str(req.fecha_solicitud)[:10]
            + " | "
            + solicitante_nombre[:30]
        )

    # Verificar que no hay números duplicados
    numeros = {}
    duplicados = []
    for req in requisiciones:
        if req.numero in numeros:
            duplicados.append(req.numero)
        numeros[req.numero] = req.id

    print("\n" + "-" * 80)
    if duplicados:
        print("ERROR: Numeros duplicados encontrados: " + str(set(duplicados)))
        return False
    else:
        print("EXITO: No hay numeros duplicados")

    # Verificar que todos tengan solicitante
    sin_solicitante = [r for r in requisiciones if not r.solicitante]
    if sin_solicitante:
        print(
            "WARNING: " + str(len(sin_solicitante)) + " requisiciones sin solicitante"
        )
    else:
        print("EXITO: Todas las requisiciones tienen solicitante")

    # Verificar que no hay TEMP- números
    con_temp = [r for r in requisiciones if r.numero.startswith("TEMP-")]
    if con_temp:
        print("ERROR: Aun hay " + str(len(con_temp)) + " numeros temporales")
        return False
    else:
        print("EXITO: No hay numeros temporales")

    return True


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        resultado = verificar_cambios()
        exit(0 if resultado else 1)
