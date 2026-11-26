let currentPage = 1;
let editingId = null;
let puntosAcopio = [];
let usuarios = [];

// Cargar entregas
async function loadEntregas(page = 1) {
    try {
        const data = await api.get(`/api/entregas/?page=${page}`);
        renderEntregas(data.results);
        renderPagination(data);
        currentPage = page;
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: "No se pudieron cargar las entregas",
        });
    }
}

// Renderizar tabla de entregas
function renderEntregas(entregas) {
    const tbody = document.getElementById("entregasTableBody");
    tbody.innerHTML = "";

    if (entregas.length === 0) {
        tbody.innerHTML =
            '<tr><td colspan="6" class="text-center">No hay entregas registradas</td></tr>';
        return;
    }

    entregas.forEach((entrega) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${entrega.pk_puntousuario}</td>
            <td>${entrega.punto_acopio_nombre}</td>
            <td>${entrega.usuario_nombre_completo}</td>
            <td>${entrega.rpu_fechaentrega}</td>
            <td>${entrega.materiales ? entrega.materiales.length : 0} materiales</td>
            <td>
                <button class="btn btn-sm btn-info" onclick="viewMateriales(${entrega.pk_puntousuario})">
                    <i class="fas fa-eye"></i>
                </button>
                <button class="btn btn-sm btn-warning" onclick="editEntrega(${entrega.pk_puntousuario}, ${entrega.fk_pkpuntoacopio}, ${entrega.fk_pkusuario}, '${entrega.rpu_fechaentrega}')">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteEntrega(${entrega.pk_puntousuario})">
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

    if (data.previous) {
        pagination.innerHTML += `
            <li class="page-item">
                <a class="page-link" href="#" onclick="loadEntregas(${currentPage - 1})">Anterior</a>
            </li>
        `;
    }

    for (let i = 1; i <= data.num_pages; i++) {
        pagination.innerHTML += `
            <li class="page-item ${i === currentPage ? "active" : ""}">
                <a class="page-link" href="#" onclick="loadEntregas(${i})">${i}</a>
            </li>
        `;
    }

    if (data.next) {
        pagination.innerHTML += `
            <li class="page-item">
                <a class="page-link" href="#" onclick="loadEntregas(${currentPage + 1})">Siguiente</a>
            </li>
        `;
    }
}

// Cargar puntos de acopio y usuarios para el formulario
async function loadSelects() {
    try {
        const puntosData = await api.get("/api/puntos-acopio/?page_size=100");
        puntosAcopio = puntosData.results;

        const usuariosData = await api.get("/api/usuarios/?page_size=100");
        usuarios = usuariosData.results;

        // Llenar selects
        const puntoSelect = document.getElementById("fk_pkpuntoacopio");
        puntoSelect.innerHTML = '<option value="">Seleccione...</option>';
        puntosAcopio.forEach((p) => {
            puntoSelect.innerHTML += `<option value="${p.pk_puntoacopio}">${p.pun_nombre}</option>`;
        });

        const usuarioSelect = document.getElementById("fk_pkusuario");
        usuarioSelect.innerHTML = '<option value="">Seleccione...</option>';
        usuarios.forEach((u) => {
            usuarioSelect.innerHTML += `<option value="${u.pk_usuario}">${u.usu_paterno} ${u.usu_materno} ${u.usu_nombre}</option>`;
        });
    } catch (error) {
        console.error("Error cargando selects:", error);
    }
}

// Abrir modal
async function openModal() {
    editingId = null;
    document.getElementById("modalTitle").textContent = "Registrar Entrega";
    document.getElementById("entregaForm").reset();
    document.getElementById("entregaId").value = "";

    await loadSelects();

    const modal = new bootstrap.Modal(document.getElementById("entregaModal"));
    modal.show();
}

// Editar entrega
async function editEntrega(id, puntoId, usuarioId, fecha) {
    editingId = id;
    document.getElementById("modalTitle").textContent = "Editar Entrega";
    document.getElementById("entregaId").value = id;

    await loadSelects();

    document.getElementById("fk_pkpuntoacopio").value = puntoId;
    document.getElementById("fk_pkusuario").value = usuarioId;
    document.getElementById("rpu_fechaentrega").value = fecha;

    const modal = new bootstrap.Modal(document.getElementById("entregaModal"));
    modal.show();
}

// Ver materiales de una entrega
async function viewMateriales(entregaId) {
    try {
        const materiales = await api.get(
            `/api/entregas/${entregaId}/materiales/`,
        );

        let html =
            '<div class="table-responsive"><table class="table table-sm">';
        html +=
            "<thead><tr><th>Material</th><th>Peso (kg)</th><th>Tipo</th><th>Empresa</th></tr></thead><tbody>";

        if (materiales.length === 0) {
            html +=
                '<tr><td colspan="4" class="text-center">Sin materiales</td></tr>';
        } else {
            materiales.forEach((m) => {
                html += `<tr>
                    <td>${m.material_tipo}</td>
                    <td>${m.pum_peso}</td>
                    <td>${m.pum_tipo}</td>
                    <td>${m.pum_empresatransporte || "-"}</td>
                </tr>`;
            });
        }

        html += "</tbody></table></div>";

        Swal.fire({
            title: "Materiales de la Entrega",
            html: html,
            width: "800px",
        });
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: "No se pudieron cargar los materiales",
        });
    }
}

// Guardar entrega
async function saveEntrega() {
    const formData = {
        fk_pkpuntoacopio: parseInt(
            document.getElementById("fk_pkpuntoacopio").value,
        ),
        fk_pkusuario: parseInt(document.getElementById("fk_pkusuario").value),
        rpu_fechaentrega: document.getElementById("rpu_fechaentrega").value,
    };

    try {
        if (editingId) {
            await api.put(`/api/entregas/${editingId}/`, formData);
            Swal.fire({
                icon: "success",
                title: "Actualizado",
                text: "Entrega actualizada correctamente",
            });
        } else {
            await api.post("/api/entregas/", formData);
            Swal.fire({
                icon: "success",
                title: "Creado",
                text: "Entrega registrada correctamente",
            });
        }

        bootstrap.Modal.getInstance(
            document.getElementById("entregaModal"),
        ).hide();
        loadEntregas(currentPage);
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: error.message,
        });
    }
}

// Eliminar entrega
function deleteEntrega(id) {
    Swal.fire({
        title: "¿Eliminar entrega?",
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
                await api.delete(`/api/entregas/${id}/`);
                Swal.fire({
                    icon: "success",
                    title: "Eliminado",
                    text: "Entrega eliminada correctamente",
                });
                loadEntregas(currentPage);
            } catch (error) {
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: "No se pudo eliminar la entrega",
                });
            }
        }
    });
}

// Cargar al iniciar
document.addEventListener("DOMContentLoaded", () => {
    loadEntregas(1);
});
