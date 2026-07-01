| Rol                          | Crear | Editar | Aprobar | Rechazar | Eliminar | Entregar | Recibir |
|------------------------------|:-----:|:------:|:-------:|:--------:|:--------:|:--------:|:-------:|
| Administrador                |   ✔   |   ✔    |   ✔     |    ✔     |    ✔     |    ✔     |   ✔     |
| Coordinador                  |   ✔   |   ✔    |   ✔     |    ✔     |    ✔     |    ✔     |   ✔     |
| Almacén                      |   ✔   |   ✔    |   ✔     |    ✔     |    ✔     |    ✔     |   ✔     |
| Supervisor de Intendencia    |   ✔   |   ✔    |   ✔     |    ✔     |    ✔     |    ✔     |   ✔     |
| Auxiliar de Intendencia      |   ✔   |   ✔    |         |          |          |          |         |
| Mantenimiento                |   ✔   |   ✔    |         |          |          |          |         |
| Supervisor de Mantenimiento  |   ✔   |   ✔    |         |          |          |          |         |
| Compras                      |   ✔   |   ✔    |         |          |          |          |         |
| Usuario (básico)             |   ✔   |   ✔    |         |          |          |          |         |

**Leyenda:**
- ✔ = Acción permitida para el rol
- "Entregar" y "Recibir" dependen de la implementación de endpoints específicos, pero el modelo lo soporta.

**Notas:**
- Solo los primeros cuatro roles pueden aprobar, rechazar y eliminar requisiciones.
- Todos los roles pueden crear y editar si tienen privilegios asignados.
- El ciclo de vida y privilegios están alineados con los decoradores y la lógica de la base de datos.
