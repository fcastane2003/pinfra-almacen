# 📊 Módulo de Reportes de Auditoría - Documentación

## Descripción General

El módulo de reportes de auditoría permite generar reportes profesionales en formato Excel que auditan el proceso de descuento de inventario en requisiciones entregadas. 

Características:
- ✅ Generación de reportes en Excel con formato profesional
- ✅ Filtrado por rango de número de requisición
- ✅ Reportes completos de todas las requisiciones
- ✅ Estadísticas de validación (OK, PARCIAL, FALLO)
- ✅ Color-coding según estado de validación
- ✅ Descarga directa de reportes generados
- ✅ Historial de reportes generados

---

## 🔌 Endpoints disponibles

### 1. Generar Reporte

**POST** `/api/reportes-auditoria/generar`

Genera un nuevo reporte de auditoría con los filtros especificados.

#### Parámetros de entrada (JSON):

```json
{
  "numero_inicio": 1,      // (opcional) Número de requisición inicial
  "numero_fin": 50,        // (opcional) Número de requisición final
  "completo": true         // (opcional) Genera reporte de todas las requisiciones
}
```

#### Ejemplos de uso:

**Reporte Completo:**
```json
{
  "completo": true
}
```

**Rango específico (REQ-1 a REQ-50):**
```json
{
  "numero_inicio": 1,
  "numero_fin": 50
}
```

**Desde una requisición:**
```json
{
  "numero_inicio": 25
}
```

**Hasta una requisición:**
```json
{
  "numero_fin": 75
}
```

#### Respuesta exitosa (200 OK):

```json
{
  "status": "success",
  "archivo": "REPORTE_AUDITORIA_REQUISICIONES_1_A_50_20260121_183922.xlsx",
  "ruta": "reportes_generados/REPORTE_AUDITORIA_REQUISICIONES_1_A_50_20260121_183922.xlsx",
  "tamaño_bytes": 35699,
  "total_lineas": 285,
  "total_requisiciones": 50,
  "estadisticas": {
    "ok": 265,
    "ok_porcentaje": 92.9,
    "parcial": 12,
    "parcial_porcentaje": 4.2,
    "fallo": 8,
    "fallo_porcentaje": 2.8
  },
  "filtros": {
    "numero_inicio": 1,
    "numero_fin": 50,
    "completo": false
  },
  "timestamp": "20260121_183922"
}
```

#### Respuesta sin datos (404 Not Found):

```json
{
  "error": "No se encontraron requisiciones con los criterios especificados",
  "status": "no_data"
}
```

#### Respuesta con error (400 Bad Request):

```json
{
  "status": "error",
  "error": "Descripción del error"
}
```

---

### 2. Listar Reportes Generados

**GET** `/api/reportes-auditoria/listar`

Obtiene la lista de todos los reportes generados.

#### Respuesta (200 OK):

```json
{
  "status": "success",
  "reportes": [
    {
      "nombre": "REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260121_183922.xlsx",
      "tamaño_bytes": 45230,
      "fecha_creacion": "2026-01-21 18:39:22"
    },
    {
      "nombre": "REPORTE_AUDITORIA_REQUISICIONES_1_A_50_20260121_183754.xlsx",
      "tamaño_bytes": 35699,
      "fecha_creacion": "2026-01-21 18:37:54"
    }
  ],
  "total": 2
}
```

---

### 3. Descargar Reporte

**GET** `/api/reportes-auditoria/descargar/{nombre_archivo}`

Descarga un reporte generado anteriormente.

#### Parámetros:

- `nombre_archivo`: Nombre exacto del archivo a descargar

#### Ejemplo:

```
GET /api/reportes-auditoria/descargar/REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260121_183922.xlsx
```

#### Respuesta:

- Status 200: Archivo Excel descargado
- Status 404: Archivo no encontrado
- Status 400: Nombre de archivo inválido

---

## 📋 Estructura del Reporte Excel

### Columnas incluidas:

| Columna | Descripción |
|---------|-------------|
| ID | Número secuencial de línea |
| Requisicion | Número de requisición |
| Fecha Solicitud | Fecha en que se solicitó |
| Fecha Entrega | Fecha en que se entregó |
| Estado Req | Estado actual de la requisición |
| Producto SKU | SKU del producto |
| Producto Nombre | Nombre del producto |
| Cantidad Solicitada | Cantidad solicitada inicialmente |
| Cantidad Entregada | Cantidad que se entregó |
| Cantidad Descontada | Cantidad descontada del inventario |
| Estado Descuento | Estado del descuento (Correcto/Descuento parcial/Sin descuento) |
| Validación | Resultado de la auditoría (OK/PARCIAL/FALLO) |
| Observaciones | Notas adicionales |

### Formato y estilos:

- **Encabezado**: Fondo azul oscuro (#1F4E78), texto blanco y bold
- **Filas OK**: Fondo verde (#C6EFCE)
- **Filas PARCIAL**: Fondo amarillo (#FFEB9C)
- **Filas FALLO**: Fondo rojo (#FFC7CE)
- **Bordes**: Líneas finas en todas las celdas
- **Encabezado congelado**: Primera fila congelada para navegación
- **Ancho de columnas**: Ajustado automáticamente a 18 caracteres

---

## 🔐 Autenticación

Todos los endpoints requieren autenticación JWT.

Header requerido:

```
Authorization: Bearer {token}
```

Obtener token:

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

---

## 💻 Ejemplos de uso

### Python con requests

```python
import requests

# Autenticación
response = requests.post(
    "http://localhost:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"}
)
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Generar reporte completo
response = requests.post(
    "http://localhost:5000/api/reportes-auditoria/generar",
    headers=headers,
    json={"completo": True}
)
print(response.json())

# Listar reportes
response = requests.get(
    "http://localhost:5000/api/reportes-auditoria/listar",
    headers=headers
)
print(response.json())

# Descargar reporte
response = requests.get(
    "http://localhost:5000/api/reportes-auditoria/descargar/REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260121_183922.xlsx",
    headers=headers
)
with open("reporte.xlsx", "wb") as f:
    f.write(response.content)
```

### cURL

```bash
# Generar reporte por rango
curl -X POST http://localhost:5000/api/reportes-auditoria/generar \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "numero_inicio": 1,
    "numero_fin": 50
  }'

# Listar reportes
curl -X GET http://localhost:5000/api/reportes-auditoria/listar \
  -H "Authorization: Bearer {token}"

# Descargar reporte
curl -X GET http://localhost:5000/api/reportes-auditoria/descargar/REPORTE_AUDITORIA_REQUISICIONES_1_A_50_20260121_183922.xlsx \
  -H "Authorization: Bearer {token}" \
  -o reporte.xlsx
```

---

## 📁 Estructura de directorios

Los reportes se guardan en el directorio: `reportes_generados/`

Estructura de nombres:

```
REPORTE_AUDITORIA_REQUISICIONES_{RANGO}_{TIMESTAMP}.xlsx

Ejemplos:
- REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260121_183922.xlsx
- REPORTE_AUDITORIA_REQUISICIONES_1_A_50_20260121_183922.xlsx
- REPORTE_AUDITORIA_REQUISICIONES_DESDE_25_20260121_183922.xlsx
- REPORTE_AUDITORIA_REQUISICIONES_HASTA_75_20260121_183922.xlsx
```

---

## 📊 Interpretación de resultados

### Estados de Validación

- **OK**: La cantidad descontada coincide exactamente con la cantidad entregada
- **PARCIAL**: Se descontó una cantidad diferente a la entregada (más o menos)
- **FALLO**: No se realizó ningún descuento del inventario

### Estadísticas

Las estadísticas muestran:
- Número de líneas en cada categoría
- Porcentaje de cada categoría sobre el total
- Total de requisiciones incluidas en el reporte

---

## 🎯 Casos de uso

### Caso 1: Auditoría completa mensual

```python
# Generar reporte mensual de todas las requisiciones entregadas
response = requests.post(
    "http://localhost:5000/api/reportes-auditoria/generar",
    headers=headers,
    json={"completo": True}
)
```

### Caso 2: Auditoría de período específico

```python
# Auditar requisiciones del 1 al 100
response = requests.post(
    "http://localhost:5000/api/reportes-auditoria/generar",
    headers=headers,
    json={"numero_inicio": 1, "numero_fin": 100}
)
```

### Caso 3: Verificar descuentos desde requisición específica

```python
# Ver todos los descuentos desde la requisición 50 en adelante
response = requests.post(
    "http://localhost:5000/api/reportes-auditoria/generar",
    headers=headers,
    json={"numero_inicio": 50}
)
```

---

## 🐛 Solución de problemas

### Error: "No se encontraron requisiciones"

Significa que no hay requisiciones entregadas en el rango especificado.

Soluciones:
- Verificar que las requisiciones existan
- Asegurar que tengan estado "Entregada"
- Intentar con un rango más amplio

### Error: "Token inválido"

Obtener un nuevo token:
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### El archivo no se descarga

Verificar:
1. Que el nombre del archivo sea exacto (copiar de la lista)
2. Que el archivo exista en el directorio `reportes_generados/`
3. Permisos de lectura del archivo

---

## 📝 Notas técnicas

- Los reportes se guardan en formato Excel (.xlsx) con openpyxl
- Cada reporte incluye un timestamp para evitar conflictos de nombres
- Los datos se obtienen directamente de la base de datos
- Los cálculos de estadísticas son en tiempo real
- Se mantiene un historial de todos los reportes generados

---

## 🚀 Futuras mejoras

- [ ] Exportación a PDF
- [ ] Exportación a CSV
- [ ] Envío por correo electrónico
- [ ] Gráficos en los reportes
- [ ] Reportes programados automáticos
- [ ] Filtros adicionales (por producto, por usuario, etc.)

---

**Versión**: 1.0  
**Creado**: 21 de enero de 2026  
**Última actualización**: 21 de enero de 2026
