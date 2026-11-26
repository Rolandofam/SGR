let resumenChart = null;

// Cargar reportes
async function loadReportes() {
    const fechaInicio = document.getElementById("fechaInicio").value;
    const fechaFin = document.getElementById("fechaFin").value;

    let queryParams = "";
    if (fechaInicio) queryParams += `&fecha_inicio=${fechaInicio}`;
    if (fechaFin) queryParams += `&fecha_fin=${fechaFin}`;

    try {
        // Cargar resumen de materiales
        const resumenData = await api.get(
            `/api/reportes/resumen-materiales/?${queryParams}`,
        );
        renderResumenChart(resumenData.resumen);

        // Cargar estadísticas de puntos de acopio
        const puntosData = await api.get(
            "/api/reportes/estadisticas-punto-acopio/",
        );
        renderPuntosStats(puntosData.estadisticas);

        // Cargar estadísticas de usuarios
        const usuariosData = await api.get(
            "/api/reportes/estadisticas-usuario/",
        );
        renderUsuariosStats(usuariosData.estadisticas);
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: "No se pudieron cargar los reportes",
        });
    }
}

// Renderizar gráfico de resumen
function renderResumenChart(resumen) {
    const ctx = document.getElementById("resumenChart").getContext("2d");

    if (resumenChart) {
        resumenChart.destroy();
    }

    if (resumen && resumen.length > 0) {
        resumenChart = new Chart(ctx, {
            type: "bar",
            data: {
                labels: resumen.map((r) => r.mat_tipo),
                datasets: [
                    {
                        label: "Peso Total (kg)",
                        data: resumen.map((r) => r.total_peso_kg),
                        backgroundColor: "#007bff",
                    },
                ],
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true },
                },
            },
        });
    }
}

// Renderizar estadísticas de puntos
function renderPuntosStats(estadisticas) {
    const tbody = document.getElementById("puntosStatsBody");
    tbody.innerHTML = "";

    if (estadisticas && estadisticas.length > 0) {
        estadisticas.forEach((p) => {
            tbody.innerHTML += `
                <tr>
                    <td>${p.nombre}</td>
                    <td>${p.total_entregas}</td>
                    <td>${p.peso_total_kg.toFixed(2)}</td>
                </tr>
            `;
        });
    } else {
        tbody.innerHTML =
            '<tr><td colspan="3" class="text-center">Sin datos</td></tr>';
    }
}

// Renderizar estadísticas de usuarios
function renderUsuariosStats(estadisticas) {
    const tbody = document.getElementById("usuariosStatsBody");
    tbody.innerHTML = "";

    if (estadisticas && estadisticas.length > 0) {
        estadisticas.forEach((u) => {
            tbody.innerHTML += `
                <tr>
                    <td>${u.nombre_completo}</td>
                    <td>${u.total_entregas}</td>
                    <td>${u.peso_total_kg.toFixed(2)}</td>
                </tr>
            `;
        });
    } else {
        tbody.innerHTML =
            '<tr><td colspan="3" class="text-center">Sin datos</td></tr>';
    }
}

// Cargar al iniciar
document.addEventListener("DOMContentLoaded", () => {
    loadReportes();
});
