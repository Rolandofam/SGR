let currentPage = 1;
let editingId = null;

// Cargar puntos de acopio
async function loadPuntos(page = 1) {
    try {
        const data = await api.get(`/api/puntos-acopio/?page=${page}`);
        renderPuntos(data.results);
        renderPagination(data);
        currentPage = page;
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: "No se pudieron cargar los puntos de acopio",
        });
    }
}

// Renderizar tabla de puntos
function renderPuntos(puntos) {
    const tbody = document.getElementById("puntosTableBody");
    tbody.innerHTML = "";

    if (puntos.length === 0) {
        tbody.innerHTML =
            '<tr><td colspan="5" class="text-center">No hay puntos de acopio registrados</td></tr>';
        return;
    }

    puntos.forEach((punto) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${punto.pk_puntoacopio}</td>
            <td>${punto.pun_nombre}</td>
            <td>${punto.pun_direccion}</td>
            <td>${punto.pun_telefono}</td>
            <td>
                <button class="btn btn-sm btn-warning" onclick="editPunto(${punto.pk_puntoacopio}, '${punto.pun_nombre}', '${punto.pun_direccion}', '${punto.pun_telefono}')">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deletePunto(${punto.pk_puntoacopio})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

// Renderizar paginación
function renderPagination(data) {
    const pagination = document.getElementById("pagination");
    pagination.innerHTML = "";

    if (data.num_pages <= 1) return;

    // Botón anterior
    if (data.previous) {
        pagination.innerHTML += `
            <li class="page-item">
                <a class="page-link" href="#" onclick="loadPuntos(${currentPage - 1})">Anterior</a>
            </li>
        `;
    }

    // Números de página
    for (let i = 1; i <= data.num_pages; i++) {
        pagination.innerHTML += `
            <li class="page-item ${i === currentPage ? "active" : ""}">
                <a class="page-link" href="#" onclick="loadPuntos(${i})">${i}</a>
            </li>
        `;
    }

    // Botón siguiente
    if (data.next) {
        pagination.innerHTML += `
            <li class="page-item">
                <a class="page-link" href="#" onclick="loadPuntos(${currentPage + 1})">Siguiente</a>
            </li>
        `;
    }
}

// Abrir modal
function openModal() {
    editingId = null;
    document.getElementById("modalTitle").textContent =
        "Agregar Punto de Acopio";
    document.getElementById("puntoForm").reset();
    document.getElementById("puntoId").value = "";

    const modal = new bootstrap.Modal(document.getElementById("puntoModal"));
    modal.show();
}

// Editar punto
function editPunto(id, nombre, direccion, telefono) {
    editingId = id;
    document.getElementById("modalTitle").textContent =
        "Editar Punto de Acopio";
    document.getElementById("puntoId").value = id;
    document.getElementById("pun_nombre").value = nombre;
    document.getElementById("pun_direccion").value = direccion;
    document.getElementById("pun_telefono").value = telefono;

    const modal = new bootstrap.Modal(document.getElementById("puntoModal"));
    modal.show();
}

// Guardar punto
async function savePunto() {
    const formData = {
        pun_nombre: document.getElementById("pun_nombre").value,
        pun_direccion: document.getElementById("pun_direccion").value,
        pun_telefono: document.getElementById("pun_telefono").value,
    };

    try {
        if (editingId) {
            await api.put(`/api/puntos-acopio/${editingId}/`, formData);
            Swal.fire({
                icon: "success",
                title: "Actualizado",
                text: "Punto de acopio actualizado correctamente",
            });
        } else {
            await api.post("/api/puntos-acopio/", formData);
            Swal.fire({
                icon: "success",
                title: "Creado",
                text: "Punto de acopio creado correctamente",
            });
        }

        bootstrap.Modal.getInstance(
            document.getElementById("puntoModal"),
        ).hide();
        loadPuntos(currentPage);
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: error.message,
        });
    }
}

// Eliminar punto
function deletePunto(id) {
    Swal.fire({
        title: "¿Eliminar punto de acopio?",
        text: "Esta acción no se puede deshacer",
        icon: "warning",
        showCancelButton: true,
        confirmButtonColor: "#d33",
        cancelButtonColor: "#3085d6",
        confirmButtonText: "Sí, eliminar",
        cancelButtonText: "Cancelar",
    }).then(async (result) => {
        if (result.isConfirmed) {
            try {
                await api.delete(`/api/puntos-acopio/${id}/`);
                Swal.fire({
                    icon: "success",
                    title: "Eliminado",
                    text: "Punto de acopio eliminado correctamente",
                });
                loadPuntos(currentPage);
            } catch (error) {
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: "No se pudo eliminar el punto de acopio",
                });
            }
        }
    });
}

// Cargar al iniciar
document.addEventListener("DOMContentLoaded", () => {
    loadPuntos(1);
});
