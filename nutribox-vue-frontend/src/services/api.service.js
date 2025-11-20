// src/services/api.service.js

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1';

const getHeaders = (isFormData = false) => {
  const headers = {};
  if (!isFormData) {
    headers['Content-Type'] = 'application/json';
  }
  const token = localStorage.getItem('nutribox_token');
  if (token) {
    headers['Authorization'] = 'Bearer ' + token;
  }
  return headers;
};

const handleResponse = async (response) => {
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(errorData.detail || 'Error en la peticion');
  }
  if (response.status === 204) {
    return {};
  }
  return response.json();
};

// Servicio API
const apiService = {
  get: async (endpoint, params = null) => {
    let url = API_BASE_URL + endpoint; 
    if (params) {
      url += '?' + (new URLSearchParams(params).toString());
    }
    const response = await fetch(url, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },

  post: async (endpoint, body) => {
    const response = await fetch(API_BASE_URL + endpoint, { 
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(body),
    });
    return handleResponse(response);
  },

  postLogin: async (endpoint, formDataParams) => {
    const response = await fetch(API_BASE_URL + endpoint, { 
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formDataParams,
    });
    return handleResponse(response);
  },

  patch: async (endpoint, body) => {
    const response = await fetch(API_BASE_URL + endpoint, { 
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify(body),
    });
    return handleResponse(response);
  },

  delete: async (endpoint) => {
    const response = await fetch(API_BASE_URL + endpoint, { 
      method: 'DELETE',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },

  // --- MÉTODOS DE NEGOCIO ---
  
  // Usuarios
  getUsers: () => apiService.get('/users'),
  updateUser: (id, data) => apiService.patch(`/users/${id}`, data),
  getMemberships: () => apiService.get('/users/membresias/list'),
  deleteUserHard: (id) => apiService.delete(`/users/${id}/force`),

  // Alimentos
  getFoods: (active = 'all') => apiService.get(`/foods?only_active=${active}`),
  deleteFoodHard: (id) => apiService.delete(`/foods/${id}/force`),

  // Menús
  getMenus: () => apiService.get('/menus-predeterminados'),
  getMenuDetail: (id) => apiService.get(`/menus-predeterminados/${id}`),
  createMenu: (data) => apiService.post('/menus-predeterminados', data),
  updateMenu: (id, data) => apiService.patch(`/menus-predeterminados/${id}`, data),
  deleteMenu: (id) => apiService.delete(`/menus-predeterminados/${id}`),
  addMenuItem: (menuId, data) => apiService.post(`/menus-predeterminados/${menuId}/items`, data),
  removeMenuItem: (menuId, alimentoId) => apiService.delete(`/menus-predeterminados/${menuId}/items/${alimentoId}`),

  // Loncheras (Pedidos Admin)
  getAdminLunchboxes: (status = null) => {
      const url = status ? `/lunchboxes/admin/all?status=${status}` : `/lunchboxes/admin/all`;
      return apiService.get(url);
  },
};

export default apiService;
