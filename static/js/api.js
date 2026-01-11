// API client para comunicación con backend
class APIClient {
    constructor(baseURL = '/api') {
        this.baseURL = baseURL;
    }
    
    getToken() {
        return localStorage.getItem('token');
    }
    
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        // Agregar token si existe
        const token = this.getToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        try {
            const response = await fetch(url, {
                ...options,
                headers
            });
            
            if (response.status === 401) {
                // Token expirado
                localStorage.removeItem('token');
                window.location.href = '/';
                return null;
            }
            
            return response;
        } catch (error) {
            console.error('Error en solicitud:', error);
            throw error;
        }
    }
    
    async get(endpoint) {
        const response = await this.request(endpoint, {
            method: 'GET'
        });
        return response?.json();
    }
    
    async post(endpoint, data) {
        const response = await this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
        return response?.json();
    }
    
    async put(endpoint, data) {
        const response = await this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
        return response?.json();
    }
    
    async delete(endpoint) {
        const response = await this.request(endpoint, {
            method: 'DELETE'
        });
        return response?.json();
    }
}

// Instancia global
const api = new APIClient();
