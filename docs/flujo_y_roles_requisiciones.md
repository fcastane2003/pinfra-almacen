# Flujo de Requisiciones y Privilegios por Rol

## Diagrama Visual del Flujo de Requisiciones

```
flowchart TD
    C[Creación (Pendiente)] -->|Editar| C
    C -->|Aprobar\nAdministrador, Coordinador, Almacén, Supervisor Intendencia| A(Aprobada)
    C -->|Rechazar\nAdministrador, Coordinador, Almacén, Supervisor Intendencia| R(Rechazada)
    C -->|Eliminar\nAdministrador, Coordinador, Almacén, Supervisor Intendencia| X(Eliminada)
    A -->|Rechazar\nAdministrador, Coordinador, Almacén, Supervisor Intendencia| R
    A -->|Eliminar\nAdministrador, Coordinador, Almacén, Supervisor Intendencia| X
    A -->|Entrega| E(Entregada)
    E -->|Recibe| F(Completada)
    C -->|Entrega| E
    R -->|Editar| C
```

Puedes visualizar este diagrama copiando el bloque en un visor Mermaid (por ejemplo, VS Code o https://mermaid.live/).

---

## Tabla Detallada de Roles y Privilegios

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
- “Entregar” y “Recibir” dependen de la implementación de endpoints específicos, pero el modelo lo soporta.

---

**Notas:**
- Solo los primeros cuatro roles pueden aprobar, rechazar y eliminar requisiciones.
- Todos los roles pueden crear y editar si tienen privilegios asignados.
- El ciclo de vida y privilegios están alineados con los decoradores y la lógica de la base de datos.
