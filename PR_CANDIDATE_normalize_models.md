# Normalize models — migration cleanup for SQLite

Resumen breve
----------------
Esta revisión limpia la migración autogenerada para normalizar modelos y la adapta para entornos SQLite. Cambios clave:

- Uso de `batch_alter_table` para operaciones seguras en SQLite.
- `safe_add_column`: comprobación de existencia antes de `ADD COLUMN` para evitar errores de columna duplicada.
- Wrappers tolerantes para `drop_table` / `create_table` que evitan fallos benignos en tablas ausentes/ya existentes.
- Eliminación o reimplementación segura de operaciones ALTER/DDL no compatibles con SQLite.

Resumen DDL (alto nivel)
------------------------

- Tablas afectadas: `productos`, `lotes`, `inventario_movimientos` (ver migración para detalles).
- Columnas añadidas: `productos.external_code` (ejemplo), `lotes.source` (ejemplo). Revisa la migración para el listado exacto.
- Índices/constraints: reconstrucción de índices donde fue necesario para mantener integridad en SQLite.

Archivos relevantes
------------------

- `alembic/versions/66490d5ab7df_normalize_models.py` — migración limpia y aplicada; revisar antes de producción: [alembic/versions/66490d5ab7df_normalize_models.py](alembic/versions/66490d5ab7df_normalize_models.py#L1)

Commit
------

- Branch: `normalize-models-cleanup-20260224`
- Commit: `ba2fabc` (chore: clean normalize models revision for SQLite — use `batch_alter_table` and safe ops)

Pruebas y validación
---------------------

Se ejecutaron las siguientes verificaciones sobre la DB restaurada y actualizada:

- Smoke tests:
  - `python tools\\smoke_tests_full.py` → endpoints críticos OK (login 200, `/api/inventario/productos` 200 — 104 productos, `/api/inventario/lotes` 200 — 91 lotes).
- Validador completo:
  - `python validador_sistema_completo.py` → salida: "SISTEMA COMPLETAMENTE FUNCIONAL!". Reporte: [reporte_validacion_sistema_20260224_135040.txt](reporte_validacion_sistema_20260224_135040.txt)

Notas de migración
------------------

- La revisión está escrita para ser idempotente en bases restauradas; usa comprobaciones y enfoques seguros para minimizar riesgo.
- Recomendación: revisar manualmente `alembic/versions/66490d5ab7df_normalize_models.py` para decidir si reemplazar las guardas `safe_*` por operaciones explícitas antes de promover a producción.

Rollback
--------

Si es necesario revertir localmente:

```bash
alembic downgrade -1
# Asegúrate de restaurar la copia de seguridad de la BD si corresponde
```

Comandos sugeridos para publicar la rama y crear el PR
-----------------------------------------------------

La rama ya fue pusheada al remoto principal del repo. Opciones para crear el PR:

1) Crear PR con `gh` (si está instalada):

```bash
gh pr create --head normalize-models-cleanup-20260224 --base main --title "Normalize models — migration cleanup for SQLite" \\
  --body-file PR_CANDIDATE_normalize_models.md
```

2) Crear PR manualmente en GitHub: https://github.com/fcastane2003/pinfra-almacen/compare/normalize-models-cleanup-20260224?expand=1

Checklist para reviewer
----------------------

- [ ] Revisar `alembic/versions/66490d5ab7df_normalize_models.py` (especialmente `batch_alter_table`, `safe_add_column` y reconstrucción de índices).
- [ ] Acordar si mantener las comprobaciones defensivas o reemplazarlas por migraciones explícitas y limitadas.
- [ ] Confirmar plan de despliegue, backups y ventana de mantenimiento antes de promover a producción.

Mensaje sugerido para reviewers
------------------------------

"Esta PR limpia y adapta la migración autogenerada para normalizar modelos, con cambios para ser compatible con SQLite (uso de `batch_alter_table` y operaciones 'safe'). Se aplicó localmente y pasaron las pruebas smoke + validador completo. Solicito revisión enfocada en `alembic/versions/66490d5ab7df_normalize_models.py` para decidir si mantener las guardas 'safe_*' o reemplazarlas por operaciones explícitas antes de promover a producción." 

Próximos pasos recomendados
-------------------------

1. Ejecutar la migración en staging con copia de la BD y correr el validador.
2. Revisar y acordar eliminación/ajuste de wrappers defensivos.
3. Merge y despliegue con backups y ventana de mantenimiento.

---
Fecha: 24 de febrero de 2026
