"""
Documentación de flujos de eliminación y recuperación de datos.

- Cuando se elimina o edita una requisición entregada/aprobada:
  - Se devuelve el stock de productos eliminados o reducidos.
  - Se descuenta stock de productos nuevos o aumentados.
  - Se registran movimientos de inventario para cada ajuste.
  - Se eliminan los detalles anteriores y se agregan los nuevos.

- Cuando el estado cambia a "Entregada":
  - Se descuenta el stock de cada artículo.
  - Se registra el consumo FIFO/PEPS en la tabla de lotes.
  - Se actualiza la cantidad entregada.

- Todos los movimientos quedan registrados en el Kardex (movimientos_inventario).
- Los logs de auditoría pueden ser archivados automáticamente con el script archivar_logs_auditoria.py.

Recomendación: Mantener esta documentación en el README o en docs/ para consulta y auditoría.
"""
