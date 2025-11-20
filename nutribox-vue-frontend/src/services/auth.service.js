import apiService from './api.service';
import { getUserDetail } from '@/utils/user';

const authService = {
  async fetchAndSaveUserDetail(userId) {
    try {
      const detailedUser = await apiService.get('/users/' + userId + '/detail');
      this.saveUserDetail(detailedUser); 
      return detailedUser;
    } catch (error) {
      console.error("Error fetching user detail by ID:", error);
      this.logout();
      throw new Error("No se pudieron cargar los detalles completos del usuario.");
    }
  },

  async login(email, password) {
    const endpoint = '/auth/login';
    const formData = new URLSearchParams();
    formData.append('username', email); 
    formData.append('password', password);

    try {
      const response = await apiService.postLogin(endpoint, formData);

      if (response.access_token) {
        this.saveToken(response.access_token);

        // --- CORRECCIÓN ---
        // Ya no buscamos en /users (que está bloqueado para normales).
        // Tomamos el ID directamente de la respuesta del login.
        const userId = response.user_id; 
        
        if (!userId) {
             throw new Error("Error: El servidor no devolvió el ID del usuario.");
        }

        // Obtenemos detalles usando el ID directo
        await this.fetchAndSaveUserDetail(userId);

      } else {
         throw new Error("Respuesta de login inválida, no se recibió token.");
      }
      return response;
    } catch (error) {
      console.error('Error en el proceso de login:', error);
      this.removeToken();
      this.removeUserDetail();
      throw error;
    }
  },

  async register(userData) {
    const endpoint = '/auth/register';
    try {
      const response = await apiService.post(endpoint, {
        nombre: userData.nombre,
        email: userData.email,
        password: userData.password,
        membresia: userData.membresia,
        rol: 'Usuario'
      });
      return response;
    } catch (error) {
      console.error('Error en registro:', error);
      throw error;
    }
  },

  saveToken(token) {
    localStorage.setItem('nutribox_token', token);
  },

  removeToken() {
    localStorage.removeItem('nutribox_token');
  },

  saveUserDetail(user) {
    localStorage.setItem('nutribox_user', JSON.stringify(user));
  },

  removeUserDetail() {
    localStorage.removeItem('nutribox_user');
  },

  isAuthenticated() {
    return !!this.getToken() && !!getUserDetail();
  },

  logout() {
    this.removeToken();
    this.removeUserDetail();
  },

  getToken() {
    return localStorage.getItem('nutribox_token');
  }
};

export default authService;
