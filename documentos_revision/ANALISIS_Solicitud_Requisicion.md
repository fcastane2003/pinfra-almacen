# 📋 Análisis - Solicitud de Requisición

**Archivo:** `Solicitud_Requisicion.docx`
**Fecha de Análisis:** 10 de diciembre de 2025

---

## 📊 Estructura Actual del Documento

El documento Word contiene un formulario con los siguientes campos:

### **Sección de Encabezado**
- **Semana:** Campo de texto para semana
- **Fecha:** Campo de fecha del solicitante

### **Datos del Solicitante**
- **Nombre del solicitante:** Campo de texto obligatorio
- **Área del Solicitante:** Campo de selección/texto
- **Turno:** Campo de texto
- **Destino:** Campo de texto

### **Tabla de Productos (9 filas)**
- **No.:** Número de línea (auto-numerado 1-9)
- **Nombre del Artículo/Producto:** Descripción del producto
- **Unidad:** Unidad de medida (ej: pcs, kg, m, etc.)
- **Cantidad:** Cantidad solicitada

---

## 🔄 Mapeo a Sistema Actual

| Campo del Documento | Campo en BD Sistema | Tipo | Obligatorio | Notas |
|---|---|---|---|---|
| Nombre del solicitante | Usuario.nombre | Select | ✅ | Se obtiene del usuario logueado |
| Fecha | Requisicion.fecha | Date | ✅ | Auto-completada |
| Área del Solicitante | Usuario.area_id | FK | ✅ | Relacionado a usuario |
| Turno | Usuario.turno_id | FK | ❌ | Campos opcionales en modelo |
| Destino | RequisicionDetalle.? | Text | ❌ | NUEVO CAMPO para agregar |
| Semana | Requisicion.? | Computed | ❌ | Se calcula automáticamente |
| Nombre del Artículo | RequisicionDetalle.producto_id | FK | ✅ | Selección de catálogo |
| Unidad | Producto.unidad | Text | ✅ | Heredada del producto |
| Cantidad | RequisicionDetalle.cantidad | Integer | ✅ | Campo ya existe |

---

## 🔧 Cambios Necesarios en el Sistema

### **1. Modelo de Base de Datos**
**Archivo a actualizar:** `src/models/requisiciones.py`

```python
# AGREGAR campo a RequisicionDetalle o crear nueva tabla
class RequisicionDetalle(BaseModel):
    ...
    destino = db.Column(db.String(200))  # NUEVO - Destino específico del producto
```

### **2. Frontend - Formulario Modal**
**Archivo a actualizar:** `templates/modules/requisiciones.html`

Cambios:
- ✅ Mostrar nombre solicitante (automático del usuario)
- ✅ Mostrar fecha (automática de hoy)
- ✅ Agregar selector de Área
- ✅ Agregar selector de Turno
- ✅ **NUEVO:** Agregar campo "Destino" en tabla de productos
- ✅ Calcular semana automáticamente

Tabla de productos:
```
Producto | Unidad | Cantidad | Destino (NUEVO)
[Select] | [Auto] | [Input]  | [Input]
```

### **3. API Backend**
**Archivo a actualizar:** `src/routes/requisiciones.py`

```python
# En POST/PUT crear_requisicion:
- Validar que destino no esté vacío (si es requerido)
- Guardar destino en cada RequisicionDetalle
```

### **4. Tabla de Visualización**
**Archivo a actualizar:** `static/js/requisiciones.js`

Agregar columna "Destino" en la tabla de detalles

---

## 📄 Propuesta de Exportación a PDF

Cuando se exporte una requisición a PDF, debe lucir similar al formato Word original:

```
╔════════════════════════════════════════════╗
║        SOLICITUD DE REQUISICIÓN            ║
╚════════════════════════════════════════════╝

Semana: __________    Fecha: ____________

DATOS DEL SOLICITANTE:
Nombre: [Usuario]
Área: [Area del usuario]
Turno: [Turno del usuario]
Destino: [Campo general o por producto]

┌─────┬──────────────────────┬────────┬──────────┬─────────────┐
│ No. │ Nombre del Artículo  │ Unidad │ Cantidad │ Destino     │
├─────┼──────────────────────┼────────┼──────────┼─────────────┤
│ 1   │ [Producto 1]         │ [Unit] │ [Cant]   │ [Destino]   │
│ 2   │ [Producto 2]         │ [Unit] │ [Cant]   │ [Destino]   │
│ ... │                      │        │          │             │
└─────┴──────────────────────┴────────┴──────────┴─────────────┘

Estado: [Pendiente/Aprobado/Rechazado]
```

---

## ✅ Plan de Implementación

### **Fase 1: Base de Datos (CRÍTICA)**
- [ ] Agregar campo `destino` a `RequisicionDetalle`
- [ ] Hacer migration (si se usa Alembic) o update directo

### **Fase 2: Backend API**
- [ ] Actualizar modelo Requisicion/RequisicionDetalle
- [ ] Actualizar endpoints POST/PUT para aceptar destino
- [ ] Actualizar respuestas GET para incluir destino

### **Fase 3: Frontend**
- [ ] Actualizar modal de requisición (agregar campo Destino)
- [ ] Actualizar tabla de detalles
- [ ] Actualizar JavaScript para enviar destino en guardar

### **Fase 4: Exportación PDF**
- [ ] Crear endpoint de exportación a PDF
- [ ] Usar html2pdf o reportlab para generar PDF
- [ ] Mantener formato similar al documento Word

---

## 💡 Recomendaciones

1. **Destino:** Actualmente en el documento es un campo global. Propongo que sea **por producto** para más granularidad.

2. **Semana:** Se puede calcular automáticamente con una función en JavaScript:
   ```javascript
   function calcularSemana(fecha) {
       const year = fecha.getFullYear();
       const week = Math.ceil((fecha.getDate() - fecha.getDay()) / 7);
       return `${year}-W${week}`;
   }
   ```

3. **Turno:** Campo opcional pero recomendado mantenerlo.

4. **Exportación:** La Tarea [5] Reportes incluirá exportación a PDF, donde podemos integrar este formato.

---

## 📝 Próximos Pasos

¿Apruebas estos cambios? Si es así, procederé a:
1. Actualizar BD con campo destino
2. Modificar templates/requisiciones.html
3. Actualizar JavaScript y API
4. Crear exportación a PDF que respete el formato original

**¿Deseas que agregue algo más al formulario o hay campos que debería eliminar?**
