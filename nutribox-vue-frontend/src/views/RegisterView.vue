<script setup>
import authService from '@/services/auth.service';
import Swal from 'sweetalert2';
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const nombre = ref('');
const email = ref('');
const password = ref('');
const membresia = ref(''); 
const router = useRouter();

const handleRegister = async () => {
  if (!nombre.value || !email.value || !password.value || !membresia.value) {
       Swal.fire('Faltan Datos', 'Por favor completa todos los campos.', 'warning');
       return;
  }
   if (password.value.length < 6) {
       Swal.fire('Contraseña Débil', 'Debe tener al menos 6 caracteres.', 'warning');
       return;
   }

  try {
      Swal.fire({ title: 'Creando cuenta...', didOpen: () => Swal.showLoading() });
      await authService.register({ nombre: nombre.value, email: email.value, password: password.value, membresia: membresia.value });
      Swal.close(); 
      
      await Swal.fire({
        icon: 'success',
        title: '¡Bienvenido a NutriBox!',
        text: 'Tu cuenta ha sido creada con éxito.',
        confirmButtonColor: '#4CAF50'
      });

      router.push('/login');
  } catch (error) {
      Swal.close(); 
      Swal.fire('Error', error.message || 'No se pudo registrar.', 'error');
  }
};
</script>

<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-soft-gradient p-4">
    <div class="card border-0 shadow-lg rounded-5 overflow-hidden login-card animate-up" style="max-width: 1000px; width: 100%;">
      <div class="row g-0">
        
        <div class="col-lg-4 d-none d-lg-block bg-register-visual">
          <div class="h-100 d-flex flex-column justify-content-center text-white p-5 bg-dark-overlay">
            <h3 class="fw-bold mb-4">Únete a la comunidad</h3>
            <ul class="list-unstyled d-grid gap-3">
                <li class="d-flex align-items-center"><i class="fas fa-check-circle text-warning me-3 fa-lg"></i><span>Planificación semanal</span></li>
                <li class="d-flex align-items-center"><i class="fas fa-check-circle text-warning me-3 fa-lg"></i><span>Control de alergias</span></li>
                <li class="d-flex align-items-center"><i class="fas fa-check-circle text-warning me-3 fa-lg"></i><span>Reportes nutricionales</span></li>
            </ul>
            <div class="mt-auto text-center opacity-50">
                <i class="fas fa-carrot fa-5x"></i>
            </div>
          </div>
        </div>
        
        <div class="col-lg-8 p-5 bg-white">
          <div class="text-center mb-4">
            <h3 class="fw-bold text-dark">Crear Cuenta</h3>
            <p class="text-muted small">Comienza tu viaje hacia loncheras más saludables.</p>
          </div>

          <form @submit.prevent="handleRegister">
            <div class="row g-3">
                <div class="col-md-6">
                    <label class="form-label small fw-bold text-secondary ms-1">Nombre Completo</label>
                    <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light">
                        <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-user"></i></span>
                        <input type="text" class="form-control bg-light border-0 py-2" placeholder="Tu nombre" v-model="nombre" required>
                    </div>
                </div>
                <div class="col-md-6">
                    <label class="form-label small fw-bold text-secondary ms-1">Correo Electrónico</label>
                    <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light">
                        <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-envelope"></i></span>
                        <input type="email" class="form-control bg-light border-0 py-2" placeholder="correo@ejemplo.com" v-model="email" required>
                    </div>
                </div>
                <div class="col-md-6">
                    <label class="form-label small fw-bold text-secondary ms-1">Contraseña</label>
                    <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light">
                        <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-lock"></i></span>
                        <input type="password" class="form-control bg-light border-0 py-2" placeholder="Min. 6 caracteres" v-model="password" required minlength="6">
                    </div>
                </div>
                <div class="col-md-6">
                    <label class="form-label small fw-bold text-secondary ms-1">Plan Inicial</label>
                    <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light">
                        <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-star"></i></span>
                        <select class="form-select bg-light border-0 py-2" v-model="membresia" required style="cursor: pointer;">
                            <option value="" disabled selected>Selecciona...</option>
                            <option value="Free">🌱 Básico (Gratis)</option>
                            <option value="Estandar">⭐ Estándar</option>
                            <option value="Premium">👑 Premium</option>
                        </select>
                    </div>
                </div>
            </div>

            <button type="submit" class="btn btn-primary-nb w-100 rounded-pill py-3 fw-bold shadow-md hover-scale mt-4">
              Registrarme
            </button>
          </form>

          <div class="text-center mt-4 pt-3 border-top">
            <p class="small text-muted mb-2">¿Ya tienes una cuenta?</p>
            <router-link to="/login" class="fw-bold text-primary-nb text-decoration-none">Inicia Sesión aquí</router-link>
            <div class="mt-2">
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
.bg-register-visual { 
    background-image: url('https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80');
    background-size: cover; background-position: center;
}
.bg-dark-overlay { background: linear-gradient(to bottom, rgba(33, 150, 243, 0.9), rgba(76, 175, 80, 0.8)); }
.btn-primary-nb { background-color: #4CAF50; border: none; color: white; }
.text-primary-nb { color: #4CAF50; }
.hover-scale:hover { transform: scale(1.02); transition: transform 0.2s; }
.animate-up { animation: slideUp 0.6s ease-out; }
@keyframes slideUp { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
</style>
