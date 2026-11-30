// Configuración de la API
const API_BASE_URL = "";

// Clase para manejar las peticiones a la API
class API {
    constructor() {
        this.baseUrl = API_BASE_URL;
    }

    // Obtener token de acceso
    getToken() {
        return localStorage.getItem("access_token");
    }

    // Obtener headers con autenticación
    getHeaders() {
        const token = this.getToken();
        const headers = {
            "Content-Type": "application/json",
        };

        if (token) {
            headers["Authorization"] = `Bearer ${token}`;
        }

        return headers;
    }

    // Manejar respuesta
    async handleResponse(response) {
        if (response.status === 401) {
            // Token expirado, intentar renovar
            const refreshed = await this.refreshToken();
            if (refreshed) {
                // Reintentar la petición original
                return true; // Indica que debe reintentarse
            } else {
                // No se pudo renovar, redirigir al login
                window.location.href = "/login/";
                return false;
            }
        }

        if (!response.ok) {
            const error = await response
                .json()
                .catch(() => ({ detail: "Error en la petición" }));
            throw new Error(
                error.detail || error.message || "Error en la petición",
            );
        }

        return response.json();
    }

    // Renovar token
    async refreshToken() {
        const refreshToken = localStorage.getItem("refresh_token");

        if (!refreshToken) {
            return false;
        }

        try {
            const response = await fetch(
                `${this.baseUrl}/api/auth/token/refresh/`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({ refresh: refreshToken }),
                },
            );

            if (response.ok) {
                const data = await response.json();
                localStorage.setItem("access_token", data.access);
                if (data.refresh) {
                    localStorage.setItem("refresh_token", data.refresh);
                }
                return true;
            }
        } catch (error) {
            console.error("Error renovando token:", error);
        }

        return false;
    }

    // GET
    async get(url, retry = false) {
        const response = await fetch(`${this.baseUrl}${url}`, {
            method: "GET",
            headers: this.getHeaders(),
        });

        const result = await this.handleResponse(response);

        if (result === true && !retry) {
            // Reintentar con nuevo token
            return this.get(url, true);
        }

        return result;
    }

    // POST
    async post(url, data, retry = false) {
        const response = await fetch(`${this.baseUrl}${url}`, {
            method: "POST",
            headers: this.getHeaders(),
            body: JSON.stringify(data),
        });

        const result = await this.handleResponse(response);

        if (result === true && !retry) {
            return this.post(url, data, true);
        }

        return result;
    }

    // PUT
    async put(url, data, retry = false) {
        const response = await fetch(`${this.baseUrl}${url}`, {
            method: "PUT",
            headers: this.getHeaders(),
            body: JSON.stringify(data),
        });

        const result = await this.handleResponse(response);

        if (result === true && !retry) {
            return this.put(url, data, true);
        }

        return result;
    }

    // DELETE
    async delete(url, retry = false) {
        const response = await fetch(`${this.baseUrl}${url}`, {
            method: "DELETE",
            headers: this.getHeaders(),
        });

        const result = await this.handleResponse(response);

        if (result === true && !retry) {
            return this.delete(url, true);
        }

        return result;
    }
}

// Instancia global de la API
const api = new API();
