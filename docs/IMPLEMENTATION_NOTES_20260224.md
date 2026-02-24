Resumen de cambios - 2026-02-24

1) Rutas / API
- Añadida la ruta `/api/inventario/lotes` (GET) y `/api/inventario/lotes/<id>` (GET) en `src/routes/inventario.py`.
- Serializador defensivo `_lote_to_dict` implementado para evitar errores por columnas faltantes.

2) Modelos
- `src/models/inventario.py`: `Lote` mapeado a las columnas reales de la BD restaurada (`codigo_lote`, `cantidad_disponible`) para compatibilidad inmediata.
- Alias y propiedades defensivas en `Producto` ya existentes (no modificadas en esta tarea).

3) Migraciones / SQL
- Generado `migrations/001_align_schema.sql` con los ALTER/UPDATE aplicados (requisiciones, ordenes_compra, facturas, requisiciones_detalle).
- Archivo dry-run original: `exported_data/mappings/dryrun_sql_log_20260224_122009.sql` (copiado parcialmente en migración).

4) Cambios en BD (compatibilidad)
- Ejecutadas las operaciones de ALTER/UPDATE en las bases de datos:
  - `instance/almacen_pinfra.db` (backup creado en `respaldos/almacen_pinfra_pre_addcols_*.db`).
  - `almacen_pinfra.db` (root) (backup creado en `respaldos/almacen_pinfra_root_pre_addcols_*.db`).
- Columnas añadidas entre otras: `entregas.cantidad`.

5) Scripts nuevos / modificados
- `tools/add_compat_columns.py`: añade `entregas.cantidad` en `instance/almacen_pinfra.db` (backup automático).
- `tools/add_compat_root_db.py`: añade `entregas.cantidad` en `almacen_pinfra.db` (backup automático).
- `migrations/001_align_schema.sql`: script de migración consolidado.

6) Validación
- Ejecutadas las pruebas de humo (`tools/smoke_tests_full.py`) y la validación integral `validador_sistema_completo.py`.
- Resultado: todos los checks funcionales críticos pasan; el validador reporta "SISTEMA COMPLETAMENTE FUNCIONAL".

7) Backups
- Varias copias previas generadas en `respaldos/` (revisar timestamps recientes). Mantenerlas para auditoría/rollback.

Próximos pasos recomendados (pendientes)
- Normalizar modelos: eliminar aliases temporales y unificar nombres canónicos; producir migraciones inversas cuando sea necesario.
- Preparar commit y PR con checklist y pruebas reproducibles.
- Revisar reglas de negocio para relleno/transformación de datos aplicadas en UPDATEs (confirmar con equipo).

Contacto
- Si quieres, hago el PR y elimino los aliases temporales en una segunda iteración.
