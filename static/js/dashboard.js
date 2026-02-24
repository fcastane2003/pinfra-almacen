// dashboard.js - Recarga dinámica de KPIs y gráficas para el dashboard

document.addEventListener("DOMContentLoaded", function () {
    cargarKPIs();
});

function cargarKPIs() {
    const fecha = document.getElementById("filtroFecha").value;
    const area = document.getElementById("filtroArea").value;
    const usuario = document.getElementById("filtroUsuario").value;
    const params = new URLSearchParams();
    if (fecha) params.append("fecha", fecha);
    if (area) params.append("area", area);
    if (usuario) params.append("usuario", usuario);
    fetch(`/api/dashboard/kpis?${params.toString()}`)
        .then((response) => response.json())
        .then((data) => {
            actualizarTarjetasKPIs(data);
            renderizarGraficaRotacion(data);
            renderizarGraficaRequisiciones(data);
        })
        .catch((error) => {
            console.error("Error al cargar KPIs:", error);
        });
}

function actualizarTarjetasKPIs(data) {
    if (data.inventario) {
        document.getElementById("totalProductos").textContent = data.inventario.cantidad_productos || 0;
    }
    if (data.stock_bajo) {
        document.getElementById("stockBajo").textContent = data.stock_bajo.total_alertas || 0;
    }
    if (data.requisiciones_estado) {
        document.getElementById("requisiciones").textContent = data.requisiciones_estado.total || 0;
    }
}

function renderizarGraficaRotacion(data) {
    if (!data.inventario || !data.inventario.top_10) return;
    const ctx = document.getElementById("graficaRotacion").getContext("2d");
    const labels = data.inventario.top_10.map(item => item.producto);
    const valores = data.inventario.top_10.map(item => item.tasa_rotacion);
    if (window.graficaRotacionChart) window.graficaRotacionChart.destroy();
    window.graficaRotacionChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Tasa de Rotación (%)",
                data: valores,
                backgroundColor: "#0066CC"
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true } }
        }
    });
}

function renderizarGraficaRequisiciones(data) {
    if (!data.requisiciones_estado || !data.requisiciones_estado.por_estado) return;
    const ctx = document.getElementById("graficaRequisiciones").getContext("2d");
    const labels = Object.keys(data.requisiciones_estado.por_estado);
    const valores = Object.values(data.requisiciones_estado.por_estado);
    if (window.graficaRequisicionesChart) window.graficaRequisicionesChart.destroy();
    window.graficaRequisicionesChart = new Chart(ctx, {
        type: "pie",
        data: {
            labels: labels,
            datasets: [{
                label: "Requisiciones",
                data: valores,
                backgroundColor: ["#28A745", "#FFC107", "#17A2B8", "#003366", "#DC3545"]
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { position: "bottom" } }
        }
    });
}
