# 📘 MANUAL DE USUARIO - MODULO REQUISICIONES CON TRAZABILIDAD

**Versión:** 2.0 (Con Trazabilidad)  
**Fecha:** 14 de Enero de 2026  
**Público:** Usuarios Finales

---

## 🎯 INTRODUCCIÓN

Este manual te guía sobre cómo usar el nuevo sistema de **Trazabilidad en Requisiciones**. 

**Lo Nuevo:** Ahora puedes confirmar que **recibiste** los productos, y el sistema registra automáticamente:
- 📝 Quién entregó (Almacenero)
- 📋 Quién recibió (Tú)
- 🕐 Cuándo se recibió
- 💬 Notas sobre la entrega

---

## 🚀 QUICK START (Lo Básico)

### Crear una Requisición (5 minutos)

1. Abre el navegador y ve a: `http://almacen-pinfra.local`
2. Inicia sesión con tus credenciales
3. Menú → **Requisiciones** → **Crear Requisición**
4. Completa:
   - Producto a solicitar
   - Cantidad
   - Destino/Ubicación
5. Haz clic en **"Guardar"**

✅ Tu requisición fue creada. Estado: **Pendiente**

### Confirmar Recepción (El Paso Importante)

Cuando el Almacén te entregue los productos:

1. Ve a **Requisiciones**
2. Busca tu requisición en estado **"Entregada"**
3. Haz clic en **"Confirmar Recepción"**
4. (Opcional) Agrega observaciones: "Productos en buen estado"
5. Haz clic en **"Aceptar"**

✅ ¡Listo! La requisición está **"Recibida"**  
✅ El sistema registró que TÚ la recibiste

---

## 📊 ESTADOS DE LA REQUISICIÓN (Flujo Completo)

```
┌─────────────┐
│  Pendiente  │  ← Acabas de crear la requisición
└──────┬──────┘
       │
       ↓
┌──────────────┐
│  Validada    │  ← Un supervisor la revisó
└──────┬───────┘
       │
       ↓
┌──────────────┐
│  Aprobada    │  ← Un coordinador la aprobó
└──────┬───────┘
       │
       ↓
┌──────────────┐
│  Entregada   │  ← El Almacén te la entregó
└──────┬───────┘
       │ TÚ CONFIRMAS AQUÍ ↓
┌──────────────┐
│  Recibida    │  ← ¡Trazabilidad completa!
└──────────────┘

¿Qué significa cada estado?

- PENDIENTE: Espera revisión (48 horas típico)
- VALIDADA: Supervisor aprobó, espera coordinador (24 horas)
- APROBADA: Listo para ser entregado por Almacén (1-2 días)
- ENTREGADA: Almacén te lo dio, espera tu confirmación
- RECIBIDA: ¡Completado! Registro finalizado
```

---

## 🔍 PANEL DE REQUISICIONES

### Ver Todas Mis Requisiciones

1. Menú → **Requisiciones**
2. Verás una tabla con:
   - Número de requisición (ej: REQ-140126-001)
   - Fecha que la creaste
   - Estado actual
   - Botones de acción

### Filtrar por Estado

En la esquina superior, usa los filtros:
- **Todas** - Muestra todas tus requisiciones
- **Pendientes** - Las que aún no se entregan
- **Entregadas** - Las que recibirás pronto (¡acción requerida!)
- **Recibidas** - Las completadas

---

## ✋ CONFIRMAR RECEPCIÓN - Paso a Paso

### Escenario Real

🎬 **Situación:** El almacenero Juan te entregó los productos de la requisición REQ-140126-001

### Pasos:

**1. Abre la Requisición**
```
Ir a: Requisiciones → Buscar REQ-140126-001
O: Usar filtro "Entregadas" para ver solo las listas para recibir
```

**2. Verifica los Datos**
```
- Producto: ✓ Correcto
- Cantidad: ✓ Son 20 unidades
- Estado: ✓ Dice "Entregada"
```

**3. Mira el Botón de Recepción**
```
Deberías ver un botón que dice:
"Confirmar Recepción" o "Recibir"
(Solo aparece cuando estado = "Entregada")
```

**4. Haz Clic en el Botón**
```
Se abre un modal/popup con:
- Campo de observaciones (opcional)
- Botón "Aceptar"
- Botón "Cancelar"
```

**5. (Opcional) Agrega Observaciones**
```
Por ejemplo:
- "Productos en excelente estado"
- "Una caja tenía esquina golpeada pero contenido OK"
- "Faltan 1 unidad, comunicado a Juan"
```

**6. Haz Clic en "Aceptar"**
```
Sistema valida y procesa:
- Cambia estado a "Recibida"
- Registra tu ID de usuario
- Registra fecha/hora actual
- Guarda tus observaciones
```

**7. ¡Listo!**
```
Verás confirmación:
"Recepción confirmada. Requisición recibida."

Estado ahora muestra: "Recibida" ✅
```

---

## 📱 QUÉ SE REGISTRA EN TRAZABILIDAD

Cuando confirmas recepción, el sistema graba esto automáticamente:

```
┌────────────────────────────────────┐
│   DATOS DE TRAZABILIDAD            │
├────────────────────────────────────┤
│ Quién Entregó:    Juan Almacén     │
│ Quién Recibió:    Patricia García  │ ← Tú
│ Fecha Recepción:  14/01/2026       │
│ Hora Recepción:   16:53:30         │
│ Observaciones:    "Estado OK"      │
│ Requisición:      REQ-140126-001   │
│ Producto:         PRUEBA-001       │
│ Cantidad:         20 unidades      │
└────────────────────────────────────┘
```

### ¿Por qué es importante?

✅ **Para Auditoría:** Queda registro de quién entregó y quién recibió  
✅ **Para Responsabilidad:** Cada persona firma digitalmente  
✅ **Para Histórico:** Si hay reclamo después, hay prueba  
✅ **Para Análisis:** Reportes muestran tiempo de entrega-recepción  

---

## ❓ PREGUNTAS FRECUENTES

### P1: ¿Qué pasa si no confirmo la recepción?
**R:** La requisición sigue en estado "Entregada". El Almacén verá que aún no confirmaste. Después de X días (típicamente 7), el sistema puede enviar recordatorio.

### P2: ¿Puedo editar la observación después?
**R:** No por ahora. La observación queda fija cuando confirmas. Si hay error, contacta a Supervisión.

### P3: ¿Quién ve esta trazabilidad?
**R:** Todos con acceso a requisiciones:
- Almacén (para saber quién recibió)
- Supervisores (para auditoría)
- Administradores (para reportes)
- Tú mismo (en tu requisición)

### P4: ¿Aparece en reportes?
**R:** Sí. En **Reportes → Movimientos de Inventario** puedes ver:
- Usuario Entrega
- Usuario Recepción
- Fecha Recepción
- Observaciones

### P5: ¿Qué pasa si confirmo y el producto viene dañado?
**R:** Aún así debes confirmar recepción. En observaciones escribe: "Recibido pero dañado - Reportado a Juan". Luego contacta a tu supervisor para proceso de devolución.

### P6: ¿Puedo confirmar recepción de otra persona?
**R:** No. Solo tú (el solicitante) o un administrador puede confirmar tu requisición.

---

## ⚠️ SITUACIONES ESPECIALES

### Requisición Incompleta

Si te entregan solo PARTE de lo solicitado:

1. Confirma recepción normalmente
2. En observaciones: "Recibido 15 de 20 unidades"
3. Contacta a supervisor para diferencia
4. Sistema registra que recibiste lo entregado

### Producto Dañado al Llegar

1. Inspecciona antes de confirmar
2. Si está dañado, NO confirmes aún
3. Reporta a Juan (Almacén) inmediatamente
4. Espera que revise/cambie
5. Luego confirma recepción

### Cambio de Destinatario

Si otra persona va a recibir en tu lugar:

1. Cuéntale esta guía primero
2. Ella hará los pasos de "Confirmar Recepción"
3. Su ID se registrará como receptora
4. En observaciones: "Recibido por Carmen en su nombre"

---

## 🎓 TIPS Y BUENAS PRÁCTICAS

### ✅ HACER

- ✅ Confirma la recepción el mismo día de la entrega
- ✅ Revisa el contenido antes de confirmar
- ✅ Sé específico en observaciones si hay problemas
- ✅ Guarda el número de requisición para referencia
- ✅ Contacta a Almacén si algo falta

### ❌ NO HACER

- ❌ No dejes requisiciones "Entregadas" sin confirmar por semanas
- ❌ No confirmes sin verificar el contenido
- ❌ No escribas observaciones vagas ("OK", "bien")
- ❌ No pierdas el número de requisición
- ❌ No confirmes si falta cantidad sin reportar

---

## 📞 SOPORTE

### ¿Problemas?

**Si hay un error técnico:**
- Contacta a: **IT@pinfra.com**
- Asunto: "Error en confirmación de recepción"
- Incluye: Número de requisición (REQ-...)

**Si hay problema con el producto:**
- Contacta a: **Juan (Almacén)** 
- Asunto: "Producto dañado o incompleto"
- Incluye: Número de requisición, foto del daño

**Si tienes pregunta sobre proceso:**
- Contacta a: **Carlos (Supervisor)**
- Asunto: "Duda sobre trazabilidad de requisiciones"

---

## 📊 EJEMPLO COMPLETO

### Un Día en la Vida de la Requisición REQ-140126-001

```
📅 LUNES 13/01/2026 - 10:00 AM
Patricia abre el sistema y crea requisición:
- Producto: Escoba
- Cantidad: 20
- Estado: "Pendiente"
✅ Sistema graba fecha/hora de creación

📅 MARTES 14/01/2026 - 9:00 AM
Carlos (Supervisor) revisa y aprueba:
- Estado: "Validada" → "Aprobada"
✅ Sistema graba quién validó

📅 MARTES 14/01/2026 - 2:00 PM
Juan (Almacén) retira del stock y entrega:
- Juan le entrega 20 escobas a Patricia
- Juan registra la entrega en el sistema
- Estado: "Entregada"
✅ Sistema graba: usuario_id = Juan

📅 MARTES 14/01/2026 - 2:15 PM
Patricia recibe las escobas:
- Las revisa: "Todo bien"
- Abre sistema
- Haz clic en "Confirmar Recepción"
- Escribe observación: "Escobas en perfecto estado"
- Presiona "Aceptar"
- Estado: "Recibida"
✅ Sistema graba:
   - usuario_recepcion_id = Patricia
   - fecha_recepcion = 14/01/2026 14:15
   - observaciones = "Escobas en perfecto estado"

📊 TRAZABILIDAD COMPLETA:
   - Quién entregó: Juan ✅
   - Quién recibió: Patricia ✅
   - Cuándo: 14/01/2026 14:15 ✅
   - Notas: "Escobas en perfecto estado" ✅
```

---

## 🎓 CERTIFICACIÓN

Después de leer este manual, deberías poder:

- [ ] Crear una requisición
- [ ] Entender los 5 estados
- [ ] Confirmar recepción correctamente
- [ ] Agregar observaciones útiles
- [ ] Saber dónde ver la trazabilidad
- [ ] Resolver problemas comunes

¿Tienes dudas? Contáctanos en IT@pinfra.com

---

**Documento:** Manual de Usuario - Requisiciones v2.0  
**Vigencia:** Hasta nuevo aviso  
**Última actualización:** 14/01/2026  
**Próxima revisión:** 30/04/2026
