<script setup>
import authService from '@/services/auth.service';
import Swal from 'sweetalert2';
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { isAdmin } from '@/utils/user';

const email = ref('');
const password = ref('');
const router = useRouter();

const handleLogin = async () => {
  if (!email.value || !password.value) {
    Swal.fire('Campos Vacíos', 'Por favor ingresa tu correo y contraseña.', 'warning');
    return;
  }

  try {
    Swal.fire({ title: 'Iniciando...', didOpen: () => Swal.showLoading() });
    await authService.login(email.value, password.value);
    Swal.close(); 

    if (isAdmin()) {
      router.push('/admin/foods');
    } else {
      router.push('/dashboard');
    }
  } catch (error) {
    Swal.close(); 
    Swal.fire('Acceso Denegado', error.message || 'Credenciales incorrectas.', 'error');
  }
};
</script>

<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-soft-gradient p-4">
    <div class="card border-0 shadow-lg rounded-5 overflow-hidden login-card animate-up" style="max-width: 900px; width: 100%;">
      <div class="row g-0">
        
        <div class="col-lg-5 d-none d-lg-block bg-login-visual">
          <div class="h-100 d-flex flex-column justify-content-center align-items-center text-white p-5 text-center bg-dark-overlay">
            <div class="bg-white text-success rounded-circle p-3 mb-4 shadow-sm">
                <i class="fas fa-leaf fa-3x"></i>
            </div>
            <h2 class="fw-bold mb-2">NutriBox</h2>
            <p class="opacity-75 small">Gestiona la alimentación de tus hijos de forma inteligente y saludable.</p>
          </div>
        </div>
        
        <div class="col-lg-7 p-5 bg-white">
          <div class="text-center mb-5">
            <h3 class="fw-bold text-dark">¡Hola de nuevo! 👋</h3>
            <p class="text-muted small">Ingresa tus credenciales para continuar.</p>
          </div>

          <form @submit.prevent="handleLogin">
            <div class="mb-4">
              <label class="form-label small fw-bold text-secondary ms-1">Correo Electrónico</label>
              <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light">
                <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-envelope"></i></span>
                <input type="email" class="form-control bg-light border-0 py-2" placeholder="ejemplo@correo.com" v-model="email" required>
              </div>
            </div>
            
            <div class="mb-4">
              <label class="form-label small fw-bold text-secondary ms-1">Contraseña</label>
              <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light">
                <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-lock"></i></span>
                <input type="password" class="form-control bg-light border-0 py-2" placeholder="••••••••" v-model="password" required>
              </div>
            </div>

            <button type="submit" class="btn btn-primary-nb w-100 rounded-pill py-3 fw-bold shadow-md hover-scale mt-2">
              Iniciar Sesión
            </button>
          </form>

          <div class="text-center mt-5 pt-3 border-top">
            <p class="small text-muted mb-2">¿Aún no tienes cuenta?</p>
            <router-link to="/register" class="btn btn-outline-primary rounded-pill px-4 btn-sm fw-bold">Crear Cuenta Gratis</router-link>
            <div class="mt-3">
                 <router-link to="/" class="text-muted small text-decoration-none"><i class="fas fa-arrow-left me-1"></i> Volver al inicio</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.bg-soft-gradient { background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%); }
.bg-login-visual { 
    background-image: url('https://images.unsplash.com/photo-1498837167922-ddd27525d352?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80');
    background-size: cover; background-position: center;
}
.bg-dark-overlay { background: linear-gradient(to bottom, rgba(76, 175, 80, 0.9), rgba(33, 150, 243, 0.8)); }
.btn-primary-nb { background-color: #4CAF50; border: none; color: white; }
.hover-scale:hover { transform: scale(1.02); transition: transform 0.2s; }
.animate-up { animation: slideUp 0.6s ease-out; }
@keyframes slideUp { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
</style>
