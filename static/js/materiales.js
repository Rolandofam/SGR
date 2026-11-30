let currentPage = 1;
let editingId = null;

// Cargar materiales
async function loadMateriales(page = 1) {
    try {
        const data = await api.get(`/api/materiales/?page=${page}`);
        renderMateriales(data.results);
        renderPagination(data);
        currentPage = page;
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: "No se pudieron cargar los materiales",
        });
    }
}

// Renderizar tabla de materiales
function renderMateriales(materiales) {
    const tbody = document.getElementById("materialesTableBody");
    tbody.innerHTML = "";

    if (materiales.length === 0) {
        tbody.innerHTML =
            '<tr><td colspan="4" class="text-center">No hay materiales registrados</td></tr>';
        return;
    }

    materiales.forEach((material) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${material.pk_material}</td>
            <td>${material.mat_tipo}</td>
            <td>${material.mat_descripcion || "-"}</td>
            <td>
                <button class="btn btn-sm btn-warning" onclick="editMaterial(${material.pk_material}, '${material.mat_tipo}', '${material.mat_descripcion || ""}')">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteMaterial(${material.pk_material})">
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
                <a class="page-link" href="#" onclick="loadMateriales(${currentPage - 1})">Anterior</a>
            </li>
        `;
    }

    for (let i = 1; i <= data.num_pages; i++) {
        pagination.innerHTML += `
            <li class="page-item ${i === currentPage ? "active" : ""}">
                <a class="page-link" href="#" onclick="loadMateriales(${i})">${i}</a>
            </li>
        `;
    }

    if (data.next) {
        pagination.innerHTML += `
            <li class="page-item">
                <a class="page-link" href="#" onclick="loadMateriales(${currentPage + 1})">Siguiente</a>
            </li>
        `;
    }
}

// Abrir modal
function openModal() {
    editingId = null;
    document.getElementById("modalTitle").textContent = "Agregar Material";
    document.getElementById("materialForm").reset();
    document.getElementById("materialId").value = "";

    const modal = new bootstrap.Modal(document.getElementById("materialModal"));
    modal.show();
}

// Editar material
function editMaterial(id, tipo, descripcion) {
    editingId = id;
    document.getElementById("modalTitle").textContent = "Editar Material";
    document.getElementById("materialId").value = id;
    document.getElementById("mat_tipo").value = tipo;
    document.getElementById("mat_descripcion").value = descripcion;

    const modal = new bootstrap.Modal(document.getElementById("materialModal"));
    modal.show();
}

// Guardar material
async function saveMaterial() {
    const formData = {
        mat_tipo: document.getElementById("mat_tipo").value,
        mat_descripcion: document.getElementById("mat_descripcion").value,
    };

    try {
        if (editingId) {
            await api.put(`/api/materiales/${editingId}/`, formData);
            Swal.fire({
                icon: "success",
                title: "Actualizado",
                text: "Material actualizado correctamente",
            });
        } else {
            await api.post("/api/materiales/", formData);
            Swal.fire({
                icon: "success",
                title: "Creado",
                text: "Material creado correctamente",
            });
        }

        bootstrap.Modal.getInstance(
            document.getElementById("materialModal"),
        ).hide();
        loadMateriales(currentPage);
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: error.message,
        });
    }
}

// Eliminar material
function deleteMaterial(id) {
    Swal.fire({
        title: "¿Eliminar material?",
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
                await api.delete(`/api/materiales/${id}/`);
                Swal.fire({
                    icon: "success",
                    title: "Eliminado",
                    text: "Material eliminado correctamente",
                });
                loadMateriales(currentPage);
            } catch (error) {
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: "No se pudo eliminar el material",
                });
            }
        }
    });
}

// Cargar al iniciar
document.addEventListener("DOMContentLoaded", () => {
    loadMateriales(1);
});
