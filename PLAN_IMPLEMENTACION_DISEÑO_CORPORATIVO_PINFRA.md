# 🎨 PLAN DE IMPLEMENTACIÓN - DISEÑO CORPORATIVO PINFRA
## Módulo de Reportes - Premium Corporativo

**Documento:** Plan de Acción Ejecutable  
**Fecha:** 10 de enero de 2026  
**Responsable:** Desarrollo y Diseño  
**Status:** 🟡 PENDIENTE IMPLEMENTACIÓN  

---

## 📋 ÍNDICE DE IMPLEMENTACIÓN

1. [Paleta Corporativa PINFRA](#paleta-corporativa-pinfra)
2. [Componentes CSS](#componentes-css)
3. [Plantillas HTML Mejoradas](#plantillas-html-mejoradas)
4. [Exportación PDF Premium](#exportación-pdf-premium)
5. [Exportación Excel Premium](#exportación-excel-premium)
6. [Checklist de Implementación](#checklist-de-implementación)

---

## 🎨 PALETA CORPORATIVA PINFRA

### Colores Oficiales

```css
/* PRIMARIOS */
--pinfra-navy: #1a3a52;      /* Azul oscuro - Profesionalismo */
--pinfra-blue: #2980b9;      /* Azul medio - Confianza */
--pinfra-sky: #3498db;       /* Azul claro - Accesibilidad */

/* ACENTOS */
--pinfra-gold: #d4a574;      /* Oro - Elegancia y calidad */
--pinfra-teal: #16a085;      /* Verde azulado - Sostenibilidad */

/* NEUTRALES */
--pinfra-white: #ffffff;     /* Blanco puro */
--pinfra-light-gray: #ecf0f1; /* Gris muy claro - Fondos */
--pinfra-medium-gray: #bdc3c7; /* Gris medio - Bordes */
--pinfra-dark-gray: #2c3e50;  /* Gris oscuro - Texto principal */

/* SEMÁFORO */
--pinfra-success: #27ae60;   /* Verde - Éxito/Positivo */
--pinfra-warning: #f39c12;   /* Naranja - Precaución */
--pinfra-danger: #e74c3c;    /* Rojo - Error/Negativo */
--pinfra-info: #3498db;      /* Azul claro - Información */
```

### Tipografía

```css
/* FUENTE PRINCIPAL */
--pinfra-font-family: 'Calibri', 'Arial', sans-serif;
--pinfra-font-weight-light: 300;
--pinfra-font-weight-regular: 400;
--pinfra-font-weight-medium: 500;
--pinfra-font-weight-bold: 700;

/* TAMAÑOS */
--pinfra-h1: 2.5rem;   /* 40px - Títulos principales */
--pinfra-h2: 2rem;     /* 32px - Subtítulos */
--pinfra-h3: 1.5rem;   /* 24px - Secciones */
--pinfra-h4: 1.25rem;  /* 20px - Subsecciones */
--pinfra-body: 1rem;   /* 16px - Texto normal */
--pinfra-small: 0.875rem; /* 14px - Texto pequeño */
--pinfra-tiny: 0.75rem; /* 12px - Texto mínimo */
```

---

## 💾 COMPONENTES CSS

### Archivo: `static/css/pinfra-corporate.css`

```css
/* ============================================
   TEMA CORPORATIVO PINFRA v2.0
   Diseño Premium para Módulo de Reportes
   ============================================ */

:root {
  /* COLORES PRIMARIOS */
  --pinfra-navy: #1a3a52;
  --pinfra-blue: #2980b9;
  --pinfra-sky: #3498db;
  --pinfra-gold: #d4a574;
  --pinfra-teal: #16a085;

  /* COLORES NEUTRALES */
  --pinfra-white: #ffffff;
  --pinfra-light-gray: #ecf0f1;
  --pinfra-medium-gray: #bdc3c7;
  --pinfra-dark-gray: #2c3e50;

  /* COLORES SEMÁFORO */
  --pinfra-success: #27ae60;
  --pinfra-warning: #f39c12;
  --pinfra-danger: #e74c3c;
  --pinfra-info: #3498db;

  /* TIPOGRAFÍA */
  --pinfra-font: 'Calibri', 'Arial', sans-serif;

  /* ESPACIADO */
  --pinfra-space-xs: 0.5rem;
  --pinfra-space-sm: 1rem;
  --pinfra-space-md: 1.5rem;
  --pinfra-space-lg: 2rem;
  --pinfra-space-xl: 3rem;

  /* BORDES */
  --pinfra-border-radius: 4px;
  --pinfra-border-radius-lg: 8px;
  --pinfra-border-width: 1px;

  /* SOMBRAS */
  --pinfra-shadow-sm: 0 2px 4px rgba(0, 0, 0, 0.1);
  --pinfra-shadow-md: 0 4px 8px rgba(0, 0, 0, 0.15);
  --pinfra-shadow-lg: 0 8px 16px rgba(0, 0, 0, 0.2);
}

/* ========== ELEMENTOS BASE ========== */

body {
  font-family: var(--pinfra-font);
  background-color: var(--pinfra-white);
  color: var(--pinfra-dark-gray);
  font-size: 16px;
  line-height: 1.6;
}

/* ========== ENCABEZADOS ========== */

.pinfra-header {
  background: linear-gradient(
    135deg,
    var(--pinfra-navy) 0%,
    var(--pinfra-blue) 100%
  );
  color: var(--pinfra-white);
  padding: 2rem;
  border-bottom: 4px solid var(--pinfra-gold);
  box-shadow: var(--pinfra-shadow-md);
  display: flex;
  align-items: center;
  gap: 1rem;
}

.pinfra-header-logo {
  width: 60px;
  height: 60px;
  background: var(--pinfra-white);
  border-radius: 4px;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.pinfra-header-logo img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.pinfra-header-title {
  flex: 1;
}

.pinfra-header-title h1 {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.pinfra-header-title p {
  margin: 4px 0 0 0;
  font-size: 12px;
  opacity: 0.9;
  text-transform: uppercase;
  letter-spacing: 1px;
}

/* ========== SUBHEADER INFO ========== */

.pinfra-subheader {
  background: var(--pinfra-light-gray);
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--pinfra-medium-gray);
  flex-wrap: wrap;
  gap: 1rem;
}

.pinfra-subheader-info {
  display: flex;
  gap: 2rem;
  flex-wrap: wrap;
}

.pinfra-subheader-info-item {
  display: flex;
  flex-direction: column;
}

.pinfra-subheader-info-label {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--pinfra-medium-gray);
  letter-spacing: 0.5px;
}

.pinfra-subheader-info-value {
  font-size: 14px;
  font-weight: 700;
  color: var(--pinfra-navy);
}

/* ========== TABLAS ========== */

.pinfra-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
  box-shadow: var(--pinfra-shadow-sm);
  border-radius: var(--pinfra-border-radius);
  overflow: hidden;
}

.pinfra-table thead {
  background: linear-gradient(
    to right,
    var(--pinfra-navy) 0%,
    var(--pinfra-blue) 100%
  );
  color: var(--pinfra-white);
  font-weight: 700;
  text-transform: uppercase;
  font-size: 12px;
  letter-spacing: 0.5px;
}

.pinfra-table th {
  padding: 1rem;
  text-align: left;
  border: none;
}

.pinfra-table td {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--pinfra-light-gray);
}

.pinfra-table tbody tr:nth-child(even) {
  background: var(--pinfra-light-gray);
}

.pinfra-table tbody tr:hover {
  background: #d9e8f2;
  transition: background-color 0.2s ease;
}

/* CELDAS ESPECIALES */

.pinfra-table .currency {
  text-align: right;
  font-weight: 600;
  color: var(--pinfra-navy);
}

.pinfra-table .status-positive {
  color: var(--pinfra-success);
  font-weight: 700;
}

.pinfra-table .status-negative {
  color: var(--pinfra-danger);
  font-weight: 700;
}

.pinfra-table .status-warning {
  color: var(--pinfra-warning);
  font-weight: 700;
}

/* ========== TARJETAS KPI ========== */

.pinfra-card {
  background: var(--pinfra-white);
  border: 1px solid var(--pinfra-medium-gray);
  border-radius: var(--pinfra-border-radius-lg);
  padding: 1.5rem;
  box-shadow: var(--pinfra-shadow-md);
  transition: all 0.3s ease;
}

.pinfra-card:hover {
  box-shadow: var(--pinfra-shadow-lg);
  transform: translateY(-2px);
}

.pinfra-card-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid var(--pinfra-light-gray);
}

.pinfra-card-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  background: var(--pinfra-light-gray);
}

.pinfra-card-title {
  margin: 0;
  font-size: 14px;
  font-weight: 700;
  text-transform: uppercase;
  color: var(--pinfra-dark-gray);
  letter-spacing: 0.5px;
}

.pinfra-card-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--pinfra-navy);
  margin: 0.5rem 0;
}

.pinfra-card-subtitle {
  font-size: 12px;
  color: var(--pinfra-medium-gray);
  margin: 0;
}

/* VARIANTES DE TARJETAS */

.pinfra-card.success {
  border-left: 4px solid var(--pinfra-success);
}

.pinfra-card.danger {
  border-left: 4px solid var(--pinfra-danger);
}

.pinfra-card.warning {
  border-left: 4px solid var(--pinfra-warning);
}

.pinfra-card.info {
  border-left: 4px solid var(--pinfra-info);
}

/* ========== BOTONES ========== */

.pinfra-btn {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: var(--pinfra-border-radius);
  font-family: var(--pinfra-font);
  font-size: 14px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  cursor: pointer;
  transition: all 0.3s ease;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.pinfra-btn-primary {
  background: linear-gradient(
    135deg,
    var(--pinfra-navy) 0%,
    var(--pinfra-blue) 100%
  );
  color: var(--pinfra-white);
  box-shadow: var(--pinfra-shadow-md);
}

.pinfra-btn-primary:hover {
  box-shadow: var(--pinfra-shadow-lg);
  transform: translateY(-2px);
}

.pinfra-btn-secondary {
  background: var(--pinfra-light-gray);
  color: var(--pinfra-navy);
  border: 2px solid var(--pinfra-blue);
}

.pinfra-btn-secondary:hover {
  background: var(--pinfra-blue);
  color: var(--pinfra-white);
}

.pinfra-btn-success {
  background: var(--pinfra-success);
  color: var(--pinfra-white);
}

.pinfra-btn-danger {
  background: var(--pinfra-danger);
  color: var(--pinfra-white);
}

/* ========== FILTROS ========== */

.pinfra-filters {
  background: var(--pinfra-light-gray);
  padding: 1.5rem 2rem;
  border-radius: var(--pinfra-border-radius-lg);
  margin-bottom: 1.5rem;
  border-top: 4px solid var(--pinfra-gold);
}

.pinfra-filters-title {
  font-size: 14px;
  font-weight: 700;
  text-transform: uppercase;
  color: var(--pinfra-navy);
  margin-top: 0;
  margin-bottom: 1rem;
  letter-spacing: 0.5px;
}

.pinfra-filters-group {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.pinfra-filters-item {
  display: flex;
  flex-direction: column;
}

.pinfra-filters-item label {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--pinfra-dark-gray);
  margin-bottom: 0.5rem;
  letter-spacing: 0.5px;
}

.pinfra-filters-item input,
.pinfra-filters-item select {
  padding: 0.75rem;
  border: 1px solid var(--pinfra-medium-gray);
  border-radius: var(--pinfra-border-radius);
  font-family: var(--pinfra-font);
  font-size: 14px;
}

.pinfra-filters-item input:focus,
.pinfra-filters-item select:focus {
  outline: none;
  border-color: var(--pinfra-blue);
  box-shadow: 0 0 0 3px rgba(41, 128, 185, 0.1);
}

/* ========== RESUMEN CONSOLIDADO ========== */

.pinfra-summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.pinfra-summary-card {
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: var(--pinfra-border-radius-lg);
  padding: 1.5rem;
  box-shadow: var(--pinfra-shadow-md);
  border-top: 4px solid var(--pinfra-gold);
}

.pinfra-summary-card h3 {
  margin: 0 0 0.5rem 0;
  font-size: 12px;
  text-transform: uppercase;
  color: var(--pinfra-navy);
  font-weight: 700;
  letter-spacing: 0.5px;
}

.pinfra-summary-card .value {
  font-size: 28px;
  font-weight: 700;
  color: var(--pinfra-navy);
  margin-bottom: 0.5rem;
}

.pinfra-summary-card .subtitle {
  font-size: 12px;
  color: var(--pinfra-medium-gray);
  margin: 0;
}

/* ========== PAGINACIÓN ========== */

.pinfra-pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.5rem;
  margin-top: 2rem;
}

.pinfra-pagination a,
.pinfra-pagination span {
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--pinfra-medium-gray);
  border-radius: var(--pinfra-border-radius);
  font-size: 14px;
  text-decoration: none;
  color: var(--pinfra-navy);
  transition: all 0.2s ease;
}

.pinfra-pagination a:hover {
  background: var(--pinfra-blue);
  color: var(--pinfra-white);
}

.pinfra-pagination .active {
  background: var(--pinfra-navy);
  color: var(--pinfra-white);
  font-weight: 700;
}

/* ========== FOOTER ========== */

.pinfra-footer {
  background: var(--pinfra-navy);
  color: var(--pinfra-white);
  padding: 2rem;
  text-align: center;
  font-size: 12px;
  margin-top: 3rem;
}

.pinfra-footer a {
  color: var(--pinfra-gold);
  text-decoration: none;
}

.pinfra-footer a:hover {
  text-decoration: underline;
}

/* ========== UTILIDADES ========== */

.pinfra-text-center {
  text-align: center;
}

.pinfra-text-right {
  text-align: right;
}

.pinfra-text-bold {
  font-weight: 700;
}

.pinfra-text-small {
  font-size: 12px;
}

.pinfra-mt-1 {
  margin-top: 1rem;
}

.pinfra-mt-2 {
  margin-top: 2rem;
}

.pinfra-mb-1 {
  margin-bottom: 1rem;
}

.pinfra-mb-2 {
  margin-bottom: 2rem;
}

.pinfra-p-1 {
  padding: 1rem;
}

.pinfra-p-2 {
  padding: 2rem;
}

/* ========== RESPONSIVE ========== */

@media (max-width: 768px) {
  .pinfra-header {
    flex-direction: column;
    text-align: center;
  }

  .pinfra-subheader {
    flex-direction: column;
    align-items: flex-start;
  }

  .pinfra-summary {
    grid-template-columns: 1fr;
  }

  .pinfra-filters-group {
    grid-template-columns: 1fr;
  }

  .pinfra-table {
    font-size: 12px;
  }

  .pinfra-table th,
  .pinfra-table td {
    padding: 0.5rem;
  }
}

@media print {
  body {
    background: var(--pinfra-white);
  }

  .pinfra-header {
    border-bottom: 4px solid var(--pinfra-gold);
    page-break-after: avoid;
  }

  .pinfra-table {
    page-break-inside: avoid;
  }

  .pinfra-btn,
  .pinfra-filters {
    display: none;
  }
}
```

---

## 🌐 PLANTILLAS HTML MEJORADAS

### Archivo: `templates/modules/reportes_mejorado_v2.html`

```html
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reportes - Almacén PINFRA</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/pinfra-corporate.css') }}">
    <style>
        .report-section {
            background: white;
            padding: 2rem;
            margin-bottom: 2rem;
            border-radius: 8px;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
        }
    </style>
</head>
<body>
    <!-- ENCABEZADO -->
    <header class="pinfra-header">
        <div class="pinfra-header-logo">
            <img src="{{ url_for('static', filename='images/logo.png') }}" alt="PINFRA">
        </div>
        <div class="pinfra-header-title">
            <h1>Reportes del Almacén</h1>
            <p>Sistema de Gestión Integral</p>
        </div>
    </header>

    <!-- SUBHEADER -->
    <div class="pinfra-subheader">
        <div class="pinfra-subheader-info">
            <div class="pinfra-subheader-info-item">
                <span class="pinfra-subheader-info-label">Generado:</span>
                <span class="pinfra-subheader-info-value" id="fecha-generacion">-</span>
            </div>
            <div class="pinfra-subheader-info-item">
                <span class="pinfra-subheader-info-label">Usuario:</span>
                <span class="pinfra-subheader-info-value" id="usuario-actual">-</span>
            </div>
        </div>
        <div>
            <button class="pinfra-btn pinfra-btn-primary" onclick="imprimirReporte()">
                📄 Imprimir
            </button>
        </div>
    </div>

    <!-- CONTENIDO PRINCIPAL -->
    <div style="padding: 2rem; background: #f8f9fa; min-height: 80vh;">
        <!-- SECCIÓN 1: RESUMEN CONSOLIDADO -->
        <section class="report-section">
            <h2 style="color: #1a3a52; border-bottom: 3px solid #d4a574; padding-bottom: 1rem; margin-top: 0;">
                📊 Balance Financiero
            </h2>
            
            <div class="pinfra-summary" id="balance-summary">
                <!-- Llenado dinámicamente -->
            </div>

            <table class="pinfra-table" id="balance-table">
                <thead>
                    <tr>
                        <th>Concepto</th>
                        <th>Cantidad</th>
                        <th>Monto Total</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>Facturas (Entradas)</td>
                        <td class="pinfra-text-center">-</td>
                        <td class="currency">-</td>
                    </tr>
                    <tr>
                        <td>Requisiciones Entregadas (Salidas)</td>
                        <td class="pinfra-text-center">-</td>
                        <td class="currency">-</td>
                    </tr>
                </tbody>
            </table>
        </section>

        <!-- SECCIÓN 2: REQUISICIONES DESGLOSADAS -->
        <section class="report-section">
            <h2 style="color: #1a3a52; border-bottom: 3px solid #d4a574; padding-bottom: 1rem;">
                📋 Requisiciones Entregadas
            </h2>

            <table class="pinfra-table" id="requisiciones-table">
                <thead>
                    <tr>
                        <th>No. Requisición</th>
                        <th>Fecha</th>
                        <th>Solicitante</th>
                        <th>Destino</th>
                        <th>Items</th>
                        <th>Valor Total</th>
                    </tr>
                </thead>
                <tbody id="requisiciones-tbody">
                    <!-- Llenado dinámicamente -->
                </tbody>
            </table>

            <div class="pinfra-pagination" id="requisiciones-paginacion">
                <!-- Llenado dinámicamente -->
            </div>
        </section>

        <!-- SECCIÓN 3: ANÁLISIS PEPS/FIFO -->
        <section class="report-section">
            <h2 style="color: #1a3a52; border-bottom: 3px solid #d4a574; padding-bottom: 1rem;">
                🔄 Análisis PEPS/FIFO
            </h2>

            <table class="pinfra-table" id="peps-table">
                <thead>
                    <tr>
                        <th>Producto</th>
                        <th>Stock Actual</th>
                        <th>Rotación</th>
                        <th>Días Inventario</th>
                        <th>Eficiencia</th>
                    </tr>
                </thead>
                <tbody id="peps-tbody">
                    <!-- Llenado dinámicamente -->
                </tbody>
            </table>
        </section>

        <!-- SECCIÓN 4: KPIs AVANZADOS -->
        <section class="report-section">
            <h2 style="color: #1a3a52; border-bottom: 3px solid #d4a574; padding-bottom: 1rem;">
                ⚡ KPIs Avanzados
            </h2>

            <div class="pinfra-summary" id="kpis-summary">
                <!-- Llenado dinámicamente -->
            </div>
        </section>

        <!-- BOTONES DE DESCARGA -->
        <section class="report-section pinfra-text-center">
            <h3 style="color: #1a3a52;">Descargar Reportes</h3>
            <div style="display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap;">
                <a href="/api/reportes/exportar-balance-pdf" class="pinfra-btn pinfra-btn-primary">
                    📄 Balance PDF
                </a>
                <a href="/api/reportes/exportar-balance-excel" class="pinfra-btn pinfra-btn-primary">
                    📊 Balance Excel
                </a>
                <a href="/api/reportes/descargar-pdf/analisis-peps-fifo" class="pinfra-btn pinfra-btn-secondary">
                    📄 PEPS/FIFO PDF
                </a>
                <a href="/api/reportes/descargar-excel/analisis-peps-fifo" class="pinfra-btn pinfra-btn-secondary">
                    📊 PEPS/FIFO Excel
                </a>
            </div>
        </section>
    </div>

    <!-- FOOTER -->
    <footer class="pinfra-footer">
        <p>Almacén PINFRA © 2026 | Sistema de Gestión Integral | Todos los derechos reservados</p>
    </footer>

    <script>
        // Cargar datos al iniciar
        document.addEventListener('DOMContentLoaded', function() {
            cargarBalanceFinanciero();
            cargarRequisiciones();
            cargarAnalisisPEPS();
            cargarKPIs();
            actualizarFecha();
        });

        function actualizarFecha() {
            const fecha = new Date();
            document.getElementById('fecha-generacion').textContent = 
                fecha.toLocaleDateString('es-MX', { 
                    day: '2-digit', 
                    month: '2-digit', 
                    year: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                });
        }

        function cargarBalanceFinanciero() {
            fetch('/api/reportes/balance-financiero')
                .then(r => r.json())
                .then(data => {
                    if (data.success) {
                        const balance = data.balance;
                        const html = `
                            <div class="pinfra-summary-card">
                                <h3>Entradas (Facturas)</h3>
                                <div class="value">${data.entradas.cantidad}</div>
                                <div class="subtitle">$${formatMoney(data.entradas.monto_total)}</div>
                            </div>
                            <div class="pinfra-summary-card">
                                <h3>Salidas (Requisiciones)</h3>
                                <div class="value">${data.salidas.cantidad}</div>
                                <div class="subtitle">$${formatMoney(data.salidas.monto_total)}</div>
                            </div>
                            <div class="pinfra-summary-card">
                                <h3>Balance</h3>
                                <div class="value" style="color: ${balance.monto >= 0 ? '#27ae60' : '#e74c3c'};">
                                    $${formatMoney(balance.monto)}
                                </div>
                                <div class="subtitle">${balance.descripcion}</div>
                            </div>
                        `;
                        document.getElementById('balance-summary').innerHTML = html;
                    }
                });
        }

        function cargarRequisiciones() {
            fetch('/api/reportes/requisiciones-desglosadas')
                .then(r => r.json())
                .then(data => {
                    if (data.success) {
                        const tbody = document.getElementById('requisiciones-tbody');
                        const html = data.tickets.map(t => `
                            <tr>
                                <td>${t.numero}</td>
                                <td>${t.fecha_entrega}</td>
                                <td>${t.solicitante}</td>
                                <td>${t.destino}</td>
                                <td class="pinfra-text-center">${t.cantidad_items}</td>
                                <td class="currency">$${formatMoney(t.subtotal)}</td>
                            </tr>
                        `).join('');
                        tbody.innerHTML = html;
                    }
                });
        }

        function cargarAnalisisPEPS() {
            fetch('/api/reportes/analisis-peps-fifo')
                .then(r => r.json())
                .then(data => {
                    if (data.data) {
                        const tbody = document.getElementById('peps-tbody');
                        const html = data.data.slice(0, 10).map(p => `
                            <tr>
                                <td>${p.nombre}</td>
                                <td class="pinfra-text-center">${p.stock_actual}</td>
                                <td class="pinfra-text-center">${p.indice_rotacion}</td>
                                <td class="pinfra-text-center">${p.dias_inventario_disponible}</td>
                                <td><span class="status-${p.eficiencia === 'Óptima' ? 'positive' : 'warning'}">${p.eficiencia}</span></td>
                            </tr>
                        `).join('');
                        tbody.innerHTML = html;
                    }
                });
        }

        function cargarKPIs() {
            fetch('/api/reportes/kpis-avanzados')
                .then(r => r.json())
                .then(data => {
                    const html = `
                        <div class="pinfra-summary-card">
                            <h3>Valor Inventario</h3>
                            <div class="value">$${formatMoney(data.inventario.valor_total)}</div>
                            <div class="subtitle">${data.inventario.productos_activos} productos activos</div>
                        </div>
                        <div class="pinfra-summary-card">
                            <h3>Stock Crítico</h3>
                            <div class="value" style="color: #e74c3c;">${data.inventario.stock_critico}</div>
                            <div class="subtitle">Requieren reabastecimiento</div>
                        </div>
                        <div class="pinfra-summary-card">
                            <h3>Precisión Inventario</h3>
                            <div class="value">${data.eficiencia.precision_inventario_porcentaje}%</div>
                            <div class="subtitle">${data.eficiencia.precision_inventario_porcentaje >= 95 ? '✅ Óptima' : '⚠️ Requiere revisión'}</div>
                        </div>
                        <div class="pinfra-summary-card">
                            <h3>Tasa Cumplimiento</h3>
                            <div class="value">${data.eficiencia.tasa_cumplimiento_compra_porcentaje}%</div>
                            <div class="subtitle">Órdenes completadas</div>
                        </div>
                    `;
                    document.getElementById('kpis-summary').innerHTML = html;
                });
        }

        function formatMoney(value) {
            return parseFloat(value || 0).toLocaleString('es-MX', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });
        }

        function imprimirReporte() {
            window.print();
        }
    </script>
</body>
</html>
```

---

## 📊 CHECKLIST DE IMPLEMENTACIÓN

### ✅ FASE 1: COMPONENTES BASE (Día 1)

- [ ] Crear `static/css/pinfra-corporate.css`
- [ ] Definir variable CSS con paleta PINFRA
- [ ] Crear componentes base (header, cards, table, buttons)
- [ ] Validar responsive design

**Tiempo:** 2-3 horas  
**Responsable:** Frontend Developer

---

### ✅ FASE 2: INTEGRACIÓN (Día 2)

- [ ] Crear `templates/modules/reportes_mejorado_v2.html`
- [ ] Integrar JavaScript de carga de datos
- [ ] Vincular con endpoints API de reportes
- [ ] Probar en navegador (Chrome, Firefox, Safari)

**Tiempo:** 2-3 horas  
**Responsable:** Frontend Developer

---

### ✅ FASE 3: IMAGEN CORPORATIVA (Día 2)

- [ ] Crear carpeta `static/images/`
- [ ] Colocar `logo.png` (200x200px, PNG transparente)
- [ ] Crear favicon PINFRA
- [ ] Validar carga en encabezado

**Tiempo:** 1-2 horas  
**Responsable:** Diseñador Gráfico

---

### ✅ FASE 4: EXPORTACIÓN PREMIUM (Día 3)

- [ ] Actualizar `ExcelExportService` con colores PINFRA
- [ ] Integrar logo en encabezado de Excel
- [ ] Actualizar estilos en PDF balance
- [ ] Probar descargas (diferentes navegadores)

**Tiempo:** 2-3 horas  
**Responsable:** Backend Developer

---

### ✅ FASE 5: TESTING Y VALIDACIÓN (Día 3)

- [ ] Test funcional: Carga de todos los reportes
- [ ] Test visual: Verificar colores PINFRA
- [ ] Test responsive: Móvil, tablet, desktop
- [ ] Test PDF/Excel: Tamaño, contenido, estilos
- [ ] Test impresión: Pagebreak, márgenes

**Tiempo:** 2-3 horas  
**Responsable:** QA

---

### ✅ FASE 6: DOCUMENTACIÓN (Día 4)

- [ ] Crear guía de uso de reportes
- [ ] Documentar nuevos estilos CSS
- [ ] Crear ejemplos de exportación
- [ ] Capacitar a usuarios

**Tiempo:** 1-2 horas  
**Responsable:** Documentation

---

## 📦 ARCHIVOS A CREAR/MODIFICAR

### Nuevos Archivos:

1. `static/css/pinfra-corporate.css` (450+ líneas)
2. `templates/modules/reportes_mejorado_v2.html` (400+ líneas)
3. `static/images/logo.png` (imagen)

### Archivos a Modificar:

1. `src/services/excel_export_service.py` (colores PINFRA)
2. `src/routes/reportes.py` (PDF premium)
3. `templates/base.html` (incluir CSS corporativo)

---

## 💰 ESTIMACIÓN DE RECURSOS

| Recurso | Cantidad | Duración |
|---------|----------|----------|
| Frontend Developer | 1 | 4-6 horas |
| Backend Developer | 1 | 2-3 horas |
| Diseñador Gráfico | 1 | 1-2 horas |
| QA | 1 | 2-3 horas |
| Technical Writer | 1 | 1-2 horas |
| **TOTAL** | **5** | **10-16 horas** |

**Costo Total Estimado:** 2-3 días de desarrollo  
**Retorno de Inversión:** Inmediato (mejor presentación, profesionalismo)

---

**Documento Generado:** 10 de enero de 2026  
**Versión:** 2.0  
**Estado:** Listo para Implementación

