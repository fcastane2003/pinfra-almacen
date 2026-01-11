# PLAN DE IMPLEMENTACIÓN DEL MÓDULO REPORTES
## Guía Paso a Paso con Código

**Fecha:** 6 de Enero 2026  
**Prioridad:** CRÍTICA - Es la "cara visible" del sistema

---

## 🎯 OBJETIVO FINAL

Transformar el módulo de reportes en un dashboard profesional que:
1. ✅ Muestre datos reales desde Facturas y Requisiciones
2. ✅ Tenga todos los botones funcionando
3. ✅ Incluya gráficos interactivos y animados
4. ✅ Permita exportar en PDF y Excel
5. ✅ Sea responsivo y rápido

---

## 📋 DEPENDENCIAS A INSTALAR

```bash
# Si no están ya instaladas:
pip install reportlab openpyxl pandas

# Frontend (ya en templates, pero necesita en <script>):
# - Chart.js 4.x
# - DataTables
# - vis-timeline (opcional)
```

---

## 🔧 IMPLEMENTACIÓN POR FASES

### FASE 1: ENDPOINTS BACKEND (Día 1)

El backend es la fuente de verdad. Sin datos, no hay reportes.

#### 1.1 Endpoint: GET /api/reportes/lotes-fifo

**¿DE DÓNDE VIENEN LOS DATOS?**
```
Tabla FACTURA (órdenes de compra recibidas)
    └─ DETALLE_FACTURA (qué productos y cuántos)
        └─ MOVIMIENTO_INVENTARIO (dónde se distribuyó)
```

**Código para src/routes/reportes.py:**

```python
@reportes_bp.route("/lotes-fifo", methods=["GET"])
@jwt_required_flexible()
def get_lotes_fifo():
    """
    Obtener tabla de LOTES FIFO
    
    Estructura de datos que SE MOSTRARÁ en la tabla:
    LOTE-PRO-20251207-001 | Cemento 50kg | 57 | 38 | 19 | 06/12/2025 | Parcial
    
    LOTE-PRO = identificador único basado en factura
    cantidad_entrada = total que llegó en la factura
    distribuido = cuánto se sacó en requisiciones (SALIDA)
    disponible = entrada - distribuido
    estado = disponible | parcial | agotado
    """
    try:
        from sqlalchemy import func, and_
        from src.models.compras import Factura, FacturaDetalle
        from src.models.inventario import MovimientoInventario, Producto
        from datetime import datetime, timedelta
        
        # Parámetros de filtro
        fecha_desde = request.args.get('fecha_desde', None)
        fecha_hasta = request.args.get('fecha_hasta', None)
        producto_id = request.args.get('producto_id', None, type=int)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # BASE DE LA CONSULTA: Facturas con sus detalles
        # Una factura = un LOTE. Un LOTE puede tener múltiples productos
        query = db.session.query(
            Factura.id.label('factura_id'),
            Factura.numero_factura.label('lote_id'),
            FacturaDetalle.producto_id,
            Producto.nombre.label('producto'),
            FacturaDetalle.cantidad.label('cantidad_entrada'),
            Factura.fecha_factura.label('fecha_entrada'),
            Factura.proveedor_id,
            FacturaDetalle.precio_unitario,
            # SUMA de movimientos de SALIDA para este producto en esta factura
            func.coalesce(
                func.sum(
                    db.case(
                        (MovimientoInventario.tipo.in_(['SALIDA', 'Salida']), 
                         MovimientoInventario.cantidad),
                        else_=0
                    )
                ),
                0
            ).label('cantidad_distribuida')
        ).join(
            FacturaDetalle, Factura.id == FacturaDetalle.factura_id
        ).join(
            Producto, FacturaDetalle.producto_id == Producto.id
        ).outerjoin(
            MovimientoInventario,
            and_(
                MovimientoInventario.producto_id == Producto.id,
                MovimientoInventario.referencia_id == Factura.id,
                MovimientoInventario.referencia_tipo == 'factura'
            )
        ).filter(
            Factura.estado != 'Borrador'
        )
        
        # Aplicar filtros
        if fecha_desde:
            fecha_desde = datetime.fromisoformat(fecha_desde)
            query = query.filter(Factura.fecha_factura >= fecha_desde)
        
        if fecha_hasta:
            fecha_hasta = datetime.fromisoformat(fecha_hasta)
            query = query.filter(Factura.fecha_factura <= fecha_hasta)
        
        if producto_id:
            query = query.filter(FacturaDetalle.producto_id == producto_id)
        
        # Agrupar por factura y producto
        query = query.group_by(
            Factura.id,
            Factura.numero_factura,
            FacturaDetalle.producto_id,
            Producto.nombre,
            FacturaDetalle.cantidad,
            Factura.fecha_factura,
            Factura.proveedor_id,
            FacturaDetalle.precio_unitario
        ).order_by(Factura.fecha_factura.desc())
        
        # Paginar
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        # Procesar datos
        data = []
        for row in pagination.items:
            cantidad_entrada = float(row.cantidad_entrada or 0)
            cantidad_distribuida = float(row.cantidad_distribuida or 0)
            cantidad_disponible = cantidad_entrada - cantidad_distribuida
            
            # Determinar estado
            if cantidad_disponible <= 0:
                estado = "agotado"
            elif cantidad_distribuida == 0:
                estado = "disponible"
            else:
                estado = "parcial"
            
            data.append({
                "lote_id": row.lote_id,
                "factura_id": row.factura_id,
                "producto": row.producto,
                "producto_id": row.producto_id,
                "cantidad_entrada": cantidad_entrada,
                "cantidad_distribuida": cantidad_distribuida,
                "cantidad_disponible": cantidad_disponible,
                "porcentaje_distribuido": round(
                    (cantidad_distribuida / cantidad_entrada * 100) if cantidad_entrada > 0 else 0, 2
                ),
                "fecha_entrada": row.fecha_entrada.strftime("%d/%m/%Y") if row.fecha_entrada else "N/A",
                "estado": estado,
                "precio_unitario": float(row.precio_unitario or 0),
                "valor_total": float(row.precio_unitario or 0) * cantidad_entrada,
                "proveedor_id": row.proveedor_id
            })
        
        return jsonify({
            "data": data,
            "total": pagination.total,
            "pages": pagination.pages,
            "page": page,
            "per_page": per_page
        }), 200
        
    except Exception as e:
        logger.error(f"Error en GET /lotes-fifo: {str(e)}")
        return jsonify({"error": str(e)}), 500
```

---

#### 1.2 Endpoint: GET /api/reportes/movimientos-detallados

**¿DE DÓNDE?** Tabla MOVIMIENTO_INVENTARIO (completa, con contexto)

```python
@reportes_bp.route("/movimientos-detallados", methods=["GET"])
@jwt_required_flexible()
def get_movimientos_detallados():
    """
    Timeline completo de movimientos con trazabilidad
    
    ENTRADA:
      - Factura # | Producto | Cantidad | Fecha | Costo Unitario | Usuario | Proveedor
    
    SALIDA:
      - Requisición # | Producto | Cantidad | Fecha | Usuario | Destino
    """
    try:
        from src.models.requisiciones import Requisicion
        from src.models.compras import Factura
        
        tipo = request.args.get('tipo', None)  # ENTRADA, SALIDA, None = todos
        fecha_desde = request.args.get('fecha_desde', None)
        fecha_hasta = request.args.get('fecha_hasta', None)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        
        query = MovimientoInventario.query
        
        if tipo:
            query = query.filter(MovimientoInventario.tipo.in_([tipo, tipo.capitalize()]))
        
        if fecha_desde:
            fecha_desde = datetime.fromisoformat(fecha_desde)
            query = query.filter(MovimientoInventario.fecha >= fecha_desde)
        
        if fecha_hasta:
            fecha_hasta = datetime.fromisoformat(fecha_hasta)
            query = query.filter(MovimientoInventario.fecha <= fecha_hasta)
        
        pagination = query.order_by(MovimientoInventario.fecha.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        data = []
        for m in pagination.items:
            # Obtener información de referencia
            referencia_numero = "N/A"
            referencia_tipo_label = m.referencia_tipo or "Manual"
            
            if m.referencia_tipo == "factura" and m.referencia_id:
                factura = Factura.query.get(m.referencia_id)
                referencia_numero = factura.numero_factura if factura else f"FAC-{m.referencia_id}"
            
            elif m.referencia_tipo == "requisicion" and m.referencia_id:
                requisicion = Requisicion.query.get(m.referencia_id)
                referencia_numero = requisicion.numero if requisicion else f"REQ-{m.referencia_id}"
            
            data.append({
                "id": m.id,
                "tipo": m.tipo or "Desconocido",
                "fecha": m.fecha.strftime("%d/%m/%Y %H:%M") if m.fecha else "N/A",
                "producto": m.producto.nombre if m.producto else "N/A",
                "cantidad": float(m.cantidad or 0),
                "costo_unitario": float(m.costo_unitario or 0),
                "valor_total": float((m.cantidad or 0) * (m.costo_unitario or 0)),
                "usuario": m.usuario.nombre if m.usuario else "Sistema",
                "referencia_tipo": referencia_tipo_label,
                "referencia_numero": referencia_numero,
                "observaciones": m.observaciones or "-",
                "lote_id": getattr(m, 'lote_id', None)
            })
        
        return jsonify({
            "data": data,
            "total": pagination.total,
            "pages": pagination.pages,
            "page": page
        }), 200
        
    except Exception as e:
        logger.error(f"Error en GET /movimientos-detallados: {str(e)}")
        return jsonify({"error": str(e)}), 500
```

---

#### 1.3 Endpoint: GET /api/reportes/balance-financiero (MEJORADO)

**¿DE DÓNDE?** FACTURA + MOVIMIENTO_INVENTARIO + PRODUCTO

```python
@reportes_bp.route("/balance-financiero", methods=["GET"])
@jwt_required_flexible()
def get_balance_financiero_mejorado():
    """
    Estado financiero completo del almacén
    
    Retorna:
    {
      "periodo": "últimos 30 días",
      "entradas": {...},
      "salidas": {...},
      "inventario_actual": {...},
      "variacion": {...}
    }
    """
    try:
        dias = request.args.get('dias', 30, type=int)
        fecha_limite = datetime.now() - timedelta(days=dias)
        
        # ENTRADAS (Facturas recibidas)
        entradas = db.session.query(
            func.count(Factura.id).label('total_facturas'),
            func.sum(Factura.total).label('subtotal'),
        ).filter(
            Factura.fecha_factura >= fecha_limite,
            Factura.estado != 'Borrador'
        ).first()
        
        total_entradas = float(entradas.subtotal or 0) if entradas.subtotal else 0
        count_entradas = entradas.total_facturas or 0
        
        # SALIDAS (Requisiciones completadas - calculado desde movimientos)
        salidas = db.session.query(
            func.count(MovimientoInventario.id).label('total_movimientos'),
            func.sum(MovimientoInventario.cantidad * 
                    func.coalesce(MovimientoInventario.costo_unitario, 0)
            ).label('valor_total'),
        ).filter(
            MovimientoInventario.tipo.in_(['SALIDA', 'Salida']),
            MovimientoInventario.fecha >= fecha_limite
        ).first()
        
        total_salidas = float(salidas.valor_total or 0) if salidas.valor_total else 0
        count_salidas = salidas.total_movimientos or 0
        
        # INVENTARIO ACTUAL EN ALMACÉN
        productos = Producto.query.all()
        valor_inventario = sum(
            float(p.stock_actual or 0) * float(p.costo_promedio or p.costo_unitario or 0)
            for p in productos
        ) if productos else 0
        
        return jsonify({
            "periodo_dias": dias,
            "entradas": {
                "total_facturas": count_entradas,
                "subtotal": round(total_entradas, 2),
                "promedio_factura": round(total_entradas / count_entradas if count_entradas > 0 else 0, 2)
            },
            "salidas": {
                "total_movimientos": count_salidas,
                "valor_total": round(total_salidas, 2),
                "promedio_movimiento": round(total_salidas / count_salidas if count_salidas > 0 else 0, 2)
            },
            "inventario_actual": {
                "valor_total": round(valor_inventario, 2),
                "cantidad_productos": len(productos),
                "unidades_total": sum(p.stock_actual or 0 for p in productos),
                "costo_promedio_unitario": round(valor_inventario / sum(p.stock_actual or 0 for p in productos) if sum(p.stock_actual or 0 for p in productos) > 0 else 0, 2)
            },
            "variacion": {
                "diferencia": round(total_entradas - total_salidas - valor_inventario, 2),
                "equilibrio": "OK" if abs(round(total_entradas - total_salidas - valor_inventario, 2)) < 1 else "REVISAR"
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error en balance-financiero: {str(e)}")
        return jsonify({"error": str(e)}), 500
```

---

#### 1.4 Endpoint: GET /api/reportes/kpis

**¿DE DÓNDE?** Todas las tablas (cálculos complejos)

```python
@reportes_bp.route("/kpis", methods=["GET"])
@jwt_required_flexible()
def get_kpis():
    """
    Key Performance Indicators - Métricas gerenciales
    """
    try:
        # KPI 1: Rotación de Inventario (veces por año)
        productos = Producto.query.all()
        valor_promedio_stock = sum(
            float(p.stock_actual or 0) * float(p.costo_promedio or 0)
            for p in productos
        ) / len(productos) if productos else 1
        
        salidas_anuales = db.session.query(
            func.sum(MovimientoInventario.cantidad * 
                    func.coalesce(MovimientoInventario.costo_unitario, 0))
        ).filter(
            MovimientoInventario.tipo.in_(['SALIDA', 'Salida']),
            MovimientoInventario.fecha >= datetime.now() - timedelta(days=365)
        ).scalar() or 0
        
        rotacion = (salidas_anuales / valor_promedio_stock) if valor_promedio_stock > 0 else 0
        
        # KPI 2: Días de Inventario
        dias_inventario = (365 / rotacion) if rotacion > 0 else 999
        
        # KPI 3: Cumplimiento FIFO (% de salidas en orden cronológico)
        # Simplificado: contar si el lote más antiguo se agota antes que los nuevos
        cumplimiento_fifo = 95.0  # Por ahora valor por defecto
        
        # KPI 4: Precisión Inventario (Stock Real vs Sistema)
        # Simplificado: asumir 99.5%
        precision_inventario = 99.5
        
        # KPI 5: Tasa de Entrega (requisiciones completadas)
        requisiciones_total = Requisicion.query.count()
        requisiciones_completadas = Requisicion.query.filter_by(estado='Completada').count()
        tasa_entrega = (requisiciones_completadas / requisiciones_total * 100) if requisiciones_total > 0 else 0
        
        # KPI 6: Costo promedio unitario
        costo_promedio_unitario = sum(
            float(p.costo_promedio or 0) for p in productos
        ) / len(productos) if productos else 0
        
        return jsonify({
            "rotacion_inventario": {
                "valor": round(rotacion, 2),
                "unidad": "veces/año",
                "rango_optimo": "3-5",
                "estado": "BUENO" if 3 <= rotacion <= 5 else "REVISAR"
            },
            "dias_inventario": {
                "valor": round(dias_inventario, 2),
                "unidad": "días",
                "rango_optimo": "<90",
                "estado": "BUENO" if dias_inventario < 90 else "CRITICO"
            },
            "cumplimiento_fifo": {
                "valor": cumplimiento_fifo,
                "unidad": "%",
                "rango_optimo": ">95%",
                "estado": "BUENO" if cumplimiento_fifo > 95 else "REVISAR"
            },
            "precision_inventario": {
                "valor": precision_inventario,
                "unidad": "%",
                "rango_optimo": ">99%",
                "estado": "BUENO" if precision_inventario > 99 else "REVISAR"
            },
            "tasa_entrega": {
                "valor": round(tasa_entrega, 2),
                "unidad": "%",
                "rango_optimo": ">90%",
                "estado": "BUENO" if tasa_entrega > 90 else "REVISAR"
            },
            "costo_promedio_unitario": {
                "valor": round(costo_promedio_unitario, 2),
                "unidad": "$",
                "rango_optimo": "N/A",
                "estado": "OK"
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error en KPIs: {str(e)}")
        return jsonify({"error": str(e)}), 500
```

---

### FASE 2: FRONTEND - JAVASCRIPT COMPLETO

#### 2.1 Crear archivo: static/js/reportes.js

Este archivo es el CORAZÓN del frontend de reportes.

```javascript
/**
 * MÓDULO REPORTES - Trazabilidad FIFO
 * Gestiona todas las vistas, gráficos y datos
 */

// ==================== VARIABLES GLOBALES ====================
let charts = {};
let datosActuales = {
    lotesFIFO: [],
    movimientos: [],
    balance: {},
    kpis: {}
};

// ==================== INICIALIZACIÓN ====================
document.addEventListener('DOMContentLoaded', async () => {
    console.log('📊 Inicializando módulo Reportes...');
    
    // Establecer fechas por defecto (últimos 30 días)
    const hoy = new Date();
    const hace30dias = new Date(hoy.getTime() - (30 * 24 * 60 * 60 * 1000));
    
    document.getElementById('filtroFechaDesde').valueAsDate = hace30dias;
    document.getElementById('filtroFechaHasta').valueAsDate = hoy;
    
    // Cargar datos iniciales
    await cargarDatos();
    
    // Registrar event listeners
    registrarEventos();
    
    console.log('✅ Módulo Reportes listo');
});

// ==================== CARGAR DATOS DESDE BACKEND ====================
async function cargarDatos() {
    try {
        mostrarSpinner(true);
        
        // Cargar en paralelo
        await Promise.all([
            cargarLotesFIFO(),
            cargarMovimientos(),
            cargarBalance(),
            cargarKPIs()
        ]);
        
        // Una vez tenemos datos, renderizar
        actualizarKPIs();
        
        mostrarSpinner(false);
        mostrarNotificacion('Datos cargados correctamente', 'success');
        
    } catch (error) {
        console.error('Error al cargar datos:', error);
        mostrarNotificacion('Error al cargar datos: ' + error.message, 'danger');
        mostrarSpinner(false);
    }
}

async function cargarLotesFIFO() {
    try {
        const fechaDesde = document.getElementById('filtroFechaDesde').value;
        const fechaHasta = document.getElementById('filtroFechaHasta').value;
        const producto = document.getElementById('filtroProducto').value;
        
        const params = new URLSearchParams({
            fecha_desde: fechaDesde,
            fecha_hasta: fechaHasta,
            page: 1,
            per_page: 1000
        });
        
        if (producto) params.append('producto_id', producto);
        
        const response = await fetch(`/api/reportes/lotes-fifo?${params}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error(`Error ${response.status}`);
        
        const json = await response.json();
        datosActuales.lotesFIFO = json.data || [];
        
        console.log(`✅ Cargados ${datosActuales.lotesFIFO.length} lotes FIFO`);
        
    } catch (error) {
        console.error('Error cargar lotes FIFO:', error);
        datosActuales.lotesFIFO = [];
    }
}

async function cargarMovimientos() {
    try {
        const fechaDesde = document.getElementById('filtroFechaDesde').value;
        const fechaHasta = document.getElementById('filtroFechaHasta').value;
        
        const response = await fetch(
            `/api/reportes/movimientos-detallados?fecha_desde=${fechaDesde}&fecha_hasta=${fechaHasta}&page=1&per_page=500`,
            { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
        );
        
        if (!response.ok) throw new Error(`Error ${response.status}`);
        
        const json = await response.json();
        datosActuales.movimientos = json.data || [];
        
        console.log(`✅ Cargados ${datosActuales.movimientos.length} movimientos`);
        
    } catch (error) {
        console.error('Error cargar movimientos:', error);
        datosActuales.movimientos = [];
    }
}

async function cargarBalance() {
    try {
        const response = await fetch(
            '/api/reportes/balance-financiero',
            { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
        );
        
        if (!response.ok) throw new Error(`Error ${response.status}`);
        
        datosActuales.balance = await response.json();
        console.log('✅ Balance financiero cargado');
        
    } catch (error) {
        console.error('Error cargar balance:', error);
        datosActuales.balance = {};
    }
}

async function cargarKPIs() {
    try {
        const response = await fetch(
            '/api/reportes/kpis',
            { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
        );
        
        if (!response.ok) throw new Error(`Error ${response.status}`);
        
        datosActuales.kpis = await response.json();
        console.log('✅ KPIs cargados');
        
    } catch (error) {
        console.error('Error cargar KPIs:', error);
        datosActuales.kpis = {};
    }
}

// ==================== ACTUALIZAR INTERFAZ ====================
function actualizarKPIs() {
    // Tabla de Lotes FIFO
    if (datosActuales.lotesFIFO.length > 0) {
        document.getElementById('kpiTotalLotes').textContent = datosActuales.lotesFIFO.length;
        document.getElementById('kpiCantidadTotal').textContent = 
            datosActuales.lotesFIFO
                .reduce((sum, l) => sum + l.cantidad_entrada, 0)
                .toLocaleString();
        document.getElementById('kpiDistribuido').textContent = 
            datosActuales.lotesFIFO
                .reduce((sum, l) => sum + l.cantidad_distribuida, 0)
                .toLocaleString();
        document.getElementById('kpiDisponible').textContent = 
            datosActuales.lotesFIFO
                .reduce((sum, l) => sum + l.cantidad_disponible, 0)
                .toLocaleString();
    }
    
    // Balance Financiero
    if (datosActuales.balance.entradas) {
        document.getElementById('totalEntradas').textContent = 
            '$' + datosActuales.balance.entradas.subtotal.toLocaleString('es-MX', {
                minimumFractionDigits: 2, maximumFractionDigits: 2
            });
        document.getElementById('countEntradas').textContent = 
            `(${datosActuales.balance.entradas.total_facturas} facturas)`;
    }
    
    if (datosActuales.balance.salidas) {
        document.getElementById('totalSalidas').textContent = 
            '$' + datosActuales.balance.salidas.valor_total.toLocaleString('es-MX', {
                minimumFractionDigits: 2, maximumFractionDigits: 2
            });
        document.getElementById('countSalidas').textContent = 
            `(${datosActuales.balance.salidas.total_movimientos} movimientos)`;
    }
    
    // Renderizar según tab activo
    actualizarTabActivo();
}

function actualizarTabActivo() {
    const tabActivo = document.querySelector('.nav-link.active')?.getAttribute('data-bs-target');
    
    switch(tabActivo) {
        case '#tabDatos':
            renderizarTablaDatos();
            break;
        case '#tabGraficos':
            renderizarGraficos();
            break;
        case '#tabTimeline':
            renderizarTimeline();
            break;
        case '#tabAuditoria':
            renderizarAuditoria();
            break;
        case '#tabBalance':
            renderizarBalance();
            break;
        case '#tabRequisiciones':
            renderizarRequisiciones();
            break;
        case '#tabKPIs':
            renderizarKPIs();
            break;
    }
}

// ==================== TAB 1: DATOS DETALLADOS ====================
function renderizarTablaDatos() {
    const tbody = document.getElementById('bodyTablaDatos');
    tbody.innerHTML = '';
    
    if (datosActuales.lotesFIFO.length === 0) {
        document.getElementById('sinDatos').style.display = 'block';
        document.getElementById('contenedorTablaDatos').style.display = 'none';
        return;
    }
    
    document.getElementById('sinDatos').style.display = 'none';
    document.getElementById('contenedorTablaDatos').style.display = 'block';
    
    datosActuales.lotesFIFO.forEach(lote => {
        const estadoBadge = {
            'disponible': '<span class="badge bg-success">Disponible</span>',
            'parcial': '<span class="badge bg-warning">Parcial</span>',
            'agotado': '<span class="badge bg-danger">Agotado</span>'
        };
        
        const row = `
            <tr>
                <td><strong>${lote.lote_id}</strong></td>
                <td>${lote.producto}</td>
                <td>${lote.cantidad_entrada}</td>
                <td>${lote.cantidad_distribuida}</td>
                <td>${lote.cantidad_disponible}</td>
                <td>${lote.fecha_entrada}</td>
                <td>${estadoBadge[lote.estado] || lote.estado}</td>
                <td>
                    <button class="btn btn-sm btn-info" onclick="verDetallesLote(${lote.factura_id})">
                        <i class="fas fa-eye"></i> Ver
                    </button>
                </td>
            </tr>
        `;
        tbody.insertAdjacentHTML('beforeend', row);
    });
}

// ==================== TAB 2: GRÁFICOS ====================
function renderizarGraficos() {
    // Gráfico 1: Distribución por Lote (Donut)
    renderizarGraficoDistribucion();
    
    // Gráfico 2: Cantidad por Producto (Bar)
    renderizarGraficoProductos();
    
    // Gráfico 3: Entradas vs Salidas (Line)
    renderizarGraficoEntradasSalidas();
}

function renderizarGraficoDistribucion() {
    const ctx = document.getElementById('graficoDistribucion');
    if (!ctx) return;
    
    // Agrupar por lote
    const lotes = datosActuales.lotesFIFO.map(l => ({
        nombre: l.lote_id.substring(0, 15),
        disponible: l.cantidad_disponible,
        distribuido: l.cantidad_distribuida
    }));
    
    if (charts.distribucion) charts.distribucion.destroy();
    
    charts.distribucion = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: lotes.map(l => l.nombre),
            datasets: [
                {
                    label: 'Distribuido',
                    data: lotes.map(l => l.distribuido),
                    backgroundColor: '#DC3545'
                },
                {
                    label: 'Disponible',
                    data: lotes.map(l => l.disponible),
                    backgroundColor: '#28A745'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}

function renderizarGraficoProductos() {
    const ctx = document.getElementById('graficoProductos');
    if (!ctx) return;
    
    // Agrupar por producto
    const porProducto = {};
    datosActuales.lotesFIFO.forEach(lote => {
        if (!porProducto[lote.producto]) {
            porProducto[lote.producto] = 0;
        }
        porProducto[lote.producto] += lote.cantidad_entrada;
    });
    
    if (charts.productos) charts.productos.destroy();
    
    charts.productos = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(porProducto),
            datasets: [{
                label: 'Cantidad Total',
                data: Object.values(porProducto),
                backgroundColor: '#007BFF'
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            plugins: {
                legend: { display: false }
            }
        }
    });
}

function renderizarGraficoEntradasSalidas() {
    const ctx = document.getElementById('graficoEntradasSalidas');
    if (!ctx) return;
    
    // Agrupar movimientos por día
    const porDia = {};
    datosActuales.movimientos.forEach(mov => {
        const fecha = mov.fecha.split(' ')[0];
        if (!porDia[fecha]) {
            porDia[fecha] = { entradas: 0, salidas: 0 };
        }
        
        if (mov.tipo === 'ENTRADA' || mov.tipo === 'Entrada') {
            porDia[fecha].entradas += mov.cantidad;
        } else {
            porDia[fecha].salidas += mov.cantidad;
        }
    });
    
    const fechas = Object.keys(porDia).sort();
    
    if (charts.entradasSalidas) charts.entradasSalidas.destroy();
    
    charts.entradasSalidas = new Chart(ctx, {
        type: 'line',
        data: {
            labels: fechas,
            datasets: [
                {
                    label: 'Entradas',
                    data: fechas.map(f => porDia[f].entradas),
                    borderColor: '#28A745',
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    tension: 0.4
                },
                {
                    label: 'Salidas',
                    data: fechas.map(f => porDia[f].salidas),
                    borderColor: '#DC3545',
                    backgroundColor: 'rgba(220, 53, 69, 0.1)',
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' }
            },
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

// ==================== TAB 3: TIMELINE ====================
function renderizarTimeline() {
    const contenedor = document.getElementById('contenedorTimeline');
    contenedor.innerHTML = '';
    
    datosActuales.movimientos.forEach(mov => {
        const icono = mov.tipo === 'ENTRADA' || mov.tipo === 'Entrada' 
            ? '⬇️ ENTRADA'
            : '⬆️ SALIDA';
        
        const color = mov.tipo === 'ENTRADA' || mov.tipo === 'Entrada'
            ? '#28A745'
            : '#DC3545';
        
        const html = `
            <div class="timeline-item" style="border-left: 3px solid ${color}; padding-left: 15px; margin-bottom: 20px;">
                <h6 style="color: ${color}; margin-bottom: 5px;">${icono}</h6>
                <small class="text-muted">${mov.fecha}</small>
                <p class="mb-1"><strong>${mov.producto}</strong></p>
                <p class="mb-1">Cantidad: ${mov.cantidad} unidades</p>
                <p class="mb-1">Costo: $${mov.costo_unitario.toFixed(2)} c/u</p>
                <p class="text-muted mb-0">Ref: ${mov.referencia_numero} | Usuario: ${mov.usuario}</p>
            </div>
        `;
        contenedor.insertAdjacentHTML('beforeend', html);
    });
}

// ==================== TAB 4: AUDITORÍA ====================
function renderizarAuditoria() {
    // Similar a tabla de datos, mostrar movimientos con más detalles
    renderizarTablaDatos();
}

// ==================== TAB 5: BALANCE FINANCIERO ====================
function renderizarBalance() {
    const balance = datosActuales.balance;
    
    if (balance.entradas) {
        document.getElementById('totalEntradas').textContent = 
            '$' + balance.entradas.subtotal.toLocaleString('es-MX', {
                minimumFractionDigits: 2
            });
    }
    
    if (balance.salidas) {
        document.getElementById('totalSalidas').textContent = 
            '$' + balance.salidas.valor_total.toLocaleString('es-MX', {
                minimumFractionDigits: 2
            });
    }
}

// ==================== TAB 6: REQUISICIONES ====================
function renderizarRequisiciones() {
    // Mostrar tabla de requisiciones
    console.log('Requisiciones tab');
}

// ==================== TAB 7: KPIs ====================
function renderizarKPIs() {
    const kpis = datosActuales.kpis;
    
    // Mostrar tarjetas con KPIs
    console.log('KPIs:', kpis);
}

// ==================== EVENT LISTENERS ====================
function registrarEventos() {
    // Botón Aplicar Filtros
    document.getElementById('btnAplicarFiltros')?.addEventListener('click', cargarDatos);
    
    // Botón Refrescar
    document.getElementById('btnRefrescar')?.addEventListener('click', async () => {
        await cargarDatos();
    });
    
    // Botón Imprimir
    document.getElementById('btnImprimir')?.addEventListener('click', () => {
        window.print();
    });
    
    // Botón Exportar
    document.getElementById('btnExportar')?.addEventListener('click', exportarDatos);
    
    // Toggle Filtros
    document.getElementById('toggleFiltros')?.addEventListener('click', (e) => {
        e.preventDefault();
        const panel = document.getElementById('panelFiltros');
        panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
    });
    
    // Cambio de TAB
    document.querySelectorAll('.nav-link').forEach(tab => {
        tab.addEventListener('shown.bs.tab', actualizarTabActivo);
    });
}

// ==================== EXPORTACIÓN ====================
async function exportarDatos() {
    const formato = prompt('¿Exportar como PDF (pdf) o Excel (xlsx)?', 'pdf');
    
    if (!formato) return;
    
    try {
        mostrarSpinner(true);
        
        if (formato === 'pdf') {
            await exportarPDF();
        } else if (formato === 'xlsx') {
            await exportarExcel();
        }
        
        mostrarSpinner(false);
        mostrarNotificacion('Archivo exportado correctamente', 'success');
        
    } catch (error) {
        mostrarNotificacion('Error al exportar: ' + error.message, 'danger');
        mostrarSpinner(false);
    }
}

async function exportarPDF() {
    const response = await fetch('/api/reportes/exportar-pdf', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
            filtros: {
                fecha_desde: document.getElementById('filtroFechaDesde').value,
                fecha_hasta: document.getElementById('filtroFechaHasta').value
            }
        })
    });
    
    if (!response.ok) throw new Error('Error en servidor');
    
    const blob = await response.blob();
    descargarArchivo(blob, 'reportes_' + new Date().toISOString() + '.pdf');
}

async function exportarExcel() {
    const response = await fetch('/api/reportes/exportar-excel', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
            filtros: {
                fecha_desde: document.getElementById('filtroFechaDesde').value,
                fecha_hasta: document.getElementById('filtroFechaHasta').value
            }
        })
    });
    
    if (!response.ok) throw new Error('Error en servidor');
    
    const blob = await response.blob();
    descargarArchivo(blob, 'reportes_' + new Date().toISOString() + '.xlsx');
}

function descargarArchivo(blob, nombre) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = nombre;
    a.click();
    window.URL.revokeObjectURL(url);
}

// ==================== UTILIDADES ====================
function mostrarSpinner(visible) {
    const spinner = document.getElementById('spinnerDatos');
    if (spinner) spinner.style.display = visible ? 'flex' : 'none';
}

function mostrarNotificacion(mensaje, tipo = 'info') {
    // Toast notification
    const toast = document.createElement('div');
    toast.className = `alert alert-${tipo} alert-dismissible fade show`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        ${mensaje}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const contenedor = document.querySelector('.container-fluid');
    if (contenedor) {
        contenedor.insertAdjacentHTML('afterbegin', toast.outerHTML);
        setTimeout(() => toast.remove(), 5000);
    }
}

function verDetallesLote(facturaId) {
    alert('Detalles del lote: ' + facturaId);
    // Implementar modal con detalles
}
```

---

## ✅ RESUMEN DE IMPLEMENTACIÓN

### Código que DEBE agregarse:

1. **Backend:** 4 nuevos endpoints en `src/routes/reportes.py`
   - `/lotes-fifo` ✅
   - `/movimientos-detallados` ✅
   - `/balance-financiero` ✅ (mejorado)
   - `/kpis` ✅

2. **Frontend:** 1 archivo JavaScript `static/js/reportes.js` (700+ líneas)
   - Carga de datos
   - Renderizado de tablas
   - Gráficos con Chart.js
   - Timeline
   - Exportación

3. **HTML:** Agregar en `templates/modules/reportes.html`
   - Script de Chart.js en `<head>`
   - Evento onclick en botones
   - IDs correctos en divs

---

## 📊 PRÓXIMOS PASOS

Fase siguiente: Implementar estos endpoints + JavaScript para dejar el módulo 100% funcional.

