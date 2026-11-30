// Funciones de autenticación

// Verificar si el usuario está autenticado
function isAuthenticated() {
    return localStorage.getItem("access_token") !== null;
}

// Cerrar sesión
function logout() {
    Swal.fire({
        title: "¿Cerrar sesión?",
        text: "Se cerrará tu sesión actual",
        icon: "question",
        showCancelButton: true,
        confirmButtonColor: "#3085d6",
        cancelButtonColor: "#d33",
        confirmButtonText: "Sí, cerrar sesión",
        cancelButtonText: "Cancelar",
    }).then((result) => {
        if (result.isConfirmed) {
            localStorage.removeItem("access_token");
            localStorage.removeItem("refresh_token");
            window.location.href = "/login/";
        }
    });
}

// Mostrar perfil
async function showProfile() {
    try {
        const user = await api.get("/api/auth/profile/");
        Swal.fire({
            title: "Perfil de Usuario",
            html: `
                <div class="text-start">
                    <p><strong>Usuario:</strong> ${user.username}</p>
                    <p><strong>Email:</strong> ${user.email || "No especificado"}</p>
                    <p><strong>Nombre:</strong> ${user.first_name} ${user.last_name}</p>
                    <p><strong>Administrador:</strong> ${user.is_staff ? "Sí" : "No"}</p>
                    <p><strong>Fecha de registro:</strong> ${new Date(user.date_joined).toLocaleDateString()}</p>
                </div>
            `,
            icon: "info",
        });
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: "No se pudo cargar el perfil",
        });
    }
}

// Redirigir si no está autenticado
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = "/login/";
    }
}

// Ejecutar al cargar la página
document.addEventListener("DOMContentLoaded", function () {
    // Verificar autenticación en páginas protegidas
    const protectedPages = [
        "dashboard",
        "puntos_acopio",
        "materiales",
        "entregas",
        "reportes",
    ];
    const currentPage = window.location.pathname;

    if (protectedPages.some((page) => currentPage.includes(page))) {
        requireAuth();
    }
});
