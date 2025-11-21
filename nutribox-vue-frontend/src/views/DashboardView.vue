<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import { getUserDetail, hasRequiredMembership } from '@/utils/user';
import authService from '@/services/auth.service';
import apiService from '@/services/api.service';
import Swal from 'sweetalert2';

const router = useRouter();
const userData = ref(null);
const isLoading = ref(true);

const canSeeEstandarFeatures = computed(() => hasRequiredMembership('Estandar'));
const canSeePremiumFeatures = computed(() => hasRequiredMembership('Premium'));

const goToPlans = () => {
  authService.logout();
  router.push('/');
};

const manageSubscription = () => {
  router.push('/perfil');
};

// --- NUEVO: Lógica de Íconos y Colores por Plan ---
const planConfig = computed(() => {
    const tipo = userData.value?.membresia?.tipo || 'Free';
    switch (tipo) {
        case 'Premium':
            return { icon: 'fa-crown', colorClass: 'text-gradient-gold', subtitle: 'Acceso total a todas las herramientas.' };
        case 'Estandar':
            return { icon: 'fa-star', colorClass: 'text-gradient-blue', subtitle: 'Funcionalidades esenciales activas.' };
        default: // Free
            return { icon: 'fa-leaf', colorClass: 'text-gradient-green', subtitle: 'Funcionalidades de exploración.' };
    }
});

const loadDashboard = async () => {
  isLoading.value = true;
  const user = getUserDetail(); 

  if (!user) {
    authService.logout();
    router.push('/login');
    return;
  }
  
  try {
    const freshDetail = await apiService.get('/users/' + user.id + '/detail');
    authService.saveUserDetail(freshDetail); 
    userData.value = freshDetail; 
    isLoading.value = false;
  } catch (error) {
    isLoading.value = false;
    Swal.fire('Error', 'No se pudo cargar el resumen del dashboard.', 'error');
    if (error.message.includes("Token inválido")) {
      authService.logout();
    }
  }
};

onMounted(() => {
  loadDashboard();
});
</script>

<template>
  <main class="flex-grow-1 p-4 bg-light-subtle">
    <div v-if="isLoading" class="text-center p-5 my-5">
      <div class="spinner-border text-primary-nb" role="status"></div>
      <p class="mt-3 text-muted fw-medium">Preparando tu panel...</p>
    </div>

    <div v-else-if="userData" class="fade-in">
      <div class="mb-5">
          <h1 class="display-6 fw-bold text-dark mb-1">
            Hola, <span class="text-gradient">{{ userData.nombre }}</span> 👋
          </h1>
          <p class="text-muted lead fs-6 mb-0">Aquí tienes el resumen de tu actividad reciente.</p>
      </div>

      <div v-if="canSeeEstandarFeatures" class="row g-4 mb-4">
          <div class="col-md-4">
              <div class="card border-0 shadow-sm rounded-4 h-100 overflow-hidden card-hover">
                  <div class="card-body p-4 d-flex align-items-center">
                      <div class="icon-box bg-success-subtle text-success rounded-4 p-3 me-3 d-flex align-items-center justify-content-center">
                          <i class="fas fa-user-astronaut fa-2x"></i>
                      </div>
                      <div>
                          <h2 class="fw-bold mb-0 text-dark display-6">{{ userData.resumen?.total_hijos || 0 }}</h2>
                          <span class="text-secondary small fw-bold text-uppercase ls-1">Hijos</span>
                      </div>
                  </div>
                  <div class="progress rounded-0" style="height: 4px;">
                      <div class="progress-bar bg-success" style="width: 100%"></div>
                  </div>
              </div>
          </div>
          <div class="col-md-4">
               <div class="card border-0 shadow-sm rounded-4 h-100 overflow-hidden card-hover">
                  <div class="card-body p-4 d-flex align-items-center">
                      <div class="icon-box bg-warning-subtle text-warning-emphasis rounded-4 p-3 me-3 d-flex align-items-center justify-content-center">
                          <i class="fas fa-box-open fa-2x"></i>
                      </div>
                      <div>
                          <h2 class="fw-bold mb-0 text-dark display-6">{{ userData.resumen?.loncheras_este_mes || 0 }}</h2>
                          <span class="text-secondary small fw-bold text-uppercase ls-1">Loncheras (Mes)</span>
                      </div>
                  </div>
                  <div class="progress rounded-0" style="height: 4px;">
                      <div class="progress-bar bg-warning" style="width: 100%"></div>
                  </div>
              </div>
          </div>
          <div class="col-md-4">
               <div class="card border-0 shadow-sm rounded-4 h-100 overflow-hidden card-hover">
                  <div class="card-body p-4 d-flex align-items-center">
                      <div class="icon-box bg-info-subtle text-info rounded-4 p-3 me-3 d-flex align-items-center justify-content-center">
                          <i class="fas fa-map-location-dot fa-2x"></i>
                      </div>
                      <div>
                          <h2 class="fw-bold mb-0 text-dark display-6">{{ userData.resumen?.total_direcciones || 0 }}</h2>
                          <span class="text-secondary small fw-bold text-uppercase ls-1">Direcciones</span>
                      </div>
                  </div>
                  <div class="progress rounded-0" style="height: 4px;">
                      <div class="progress-bar bg-info" :style="{ width: (userData.resumen?.total_direcciones / (userData.membresia?.max_direcciones || 1)) * 100 + '%' }"></div>
                  </div>
              </div>
          </div>
      </div>

      <div v-else class="row mb-4">
          <div class="col-12">
              <div class="card p-5 text-center border-0 shadow-sm rounded-4 bg-white position-relative overflow-hidden">
                  <div class="position-relative z-1">
                      <div class="mb-3">
                        <i class="fas fa-rocket text-warning mb-3 fa-4x"></i>
                      </div>
                      <h3 class="fw-bold text-dark">¡Desbloquea todo el potencial!</h3>
                      <p class="text-muted mb-4 mx-auto" style="max-width: 600px;">
                          Actualmente estás en el <strong>Plan Gratuito</strong>. Actualiza para gestionar hijos, crear loncheras personalizadas y acceder a estadísticas detalladas.
                      </p>
                      <button @click="goToPlans" class="btn btn-warning text-dark fw-bold rounded-pill px-5 py-2 shadow-sm hover-scale">
                        Ver Planes Premium
                      </button>
                  </div>
              </div>
          </div>
      </div>

      <div class="row g-4">
          
          <div class="col-lg-5">
              <div class="card border-0 shadow-sm rounded-4 h-100 bg-dark text-white position-relative overflow-hidden membership-card">
                  <div class="position-absolute top-0 end-0 opacity-10 translate-middle-y pe-3 pt-5">
                      <i :class="['fas', planConfig.icon, 'fa-10x']"></i>
                  </div>

                  <div class="card-body p-5 d-flex flex-column justify-content-center position-relative z-1">
                      <h6 class="text-white-50 text-uppercase fw-bold ls-1 mb-3">Tu Plan Actual</h6>
                      <h1 :class="['display-4', 'fw-bold', 'mb-2', planConfig.colorClass]">
                          {{ userData.membresia?.tipo || 'Free' }}
                      </h1>
                      
                      <p class="text-white-50 mb-4 lead fs-6">
                          {{ planConfig.subtitle }}
                      </p>
                      
                      <div class="mt-auto pt-3 border-top border-secondary border-opacity-25">
                           <button @click="manageSubscription" class="btn btn-outline-light rounded-pill px-4 btn-sm fw-medium">
                                  {{ userData.membresia?.tipo === 'Premium' ? 'Gestionar Suscripción' : 'Mejorar Plan' }}
                           </button>
                      </div>
                  </div>
              </div>
          </div>

          <div class="col-lg-7">
               <div class="card border-0 shadow-sm rounded-4 h-100 bg-white">
                  <div class="card-header bg-white border-0 pt-4 px-4 pb-0">
                      <h5 class="fw-bold text-dark mb-0">Acceso Rápido</h5>
                  </div>
                  <div class="card-body p-4">
                       <div class="row g-3" v-if="canSeeEstandarFeatures">
                          
                          <div class="col-sm-6" v-if="canSeePremiumFeatures">
                              <router-link to="/crear-lonchera" class="btn action-card w-100 h-100 p-3 text-start rounded-4 d-flex align-items-center">
                                  <div class="action-icon bg-success text-white rounded-circle p-3 me-3"><i class="fas fa-plus fa-lg"></i></div>
                                  <div>
                                      <h6 class="fw-bold text-dark mb-0">Crear Lonchera</h6>
                                      <small class="text-muted">Armar menú</small>
                                  </div>
                              </router-link>
                          </div>
                          
                          <div class="col-sm-6">
                              <router-link to="/hijos" class="btn action-card w-100 h-100 p-3 text-start rounded-4 d-flex align-items-center">
                                  <div class="action-icon bg-primary text-white rounded-circle p-3 me-3"><i class="fas fa-users-cog fa-lg"></i></div>
                                  <div>
                                      <h6 class="fw-bold text-dark mb-0">Mis Hijos</h6>
                                      <small class="text-muted">Perfiles</small>
                                  </div>
                              </router-link>
                          </div>

                          <div class="col-sm-6" v-if="canSeePremiumFeatures">
                              <router-link to="/restricciones" class="btn action-card w-100 h-100 p-3 text-start rounded-4 d-flex align-items-center">
                                  <div class="action-icon bg-danger text-white rounded-circle p-3 me-3"><i class="fas fa-shield-alt fa-lg"></i></div>
                                  <div>
                                      <h6 class="fw-bold text-dark mb-0">Restricciones</h6>
                                      <small class="text-muted">Seguridad</small>
                                  </div>
                              </router-link>
                          </div>
                          
                          <div class="col-sm-6">
                              <router-link to="/estadisticas" class="btn action-card w-100 h-100 p-3 text-start rounded-4 d-flex align-items-center">
                                  <div class="action-icon bg-warning text-dark rounded-circle p-3 me-3"><i class="fas fa-chart-pie fa-lg"></i></div>
                                  <div>
                                      <h6 class="fw-bold text-dark mb-0">Reportes</h6>
                                      <small class="text-muted">Ver datos</small>
                                  </div>
                              </router-link>
                          </div>
                       </div>

                       <div v-else class="row g-3">
                            <div class="col-12">
                                <router-link to="/menus" class="btn action-card w-100 h-100 p-4 text-start rounded-4 d-flex align-items-center">
                                  <div class="action-icon bg-info text-white rounded-circle p-3 me-3"><i class="fas fa-book-open fa-lg"></i></div>
                                  <div>
                                      <h6 class="fw-bold text-dark mb-1">Explorar Menús</h6>
                                      <small class="text-muted d-block">Consulta nuestro catálogo de recetas y sugerencias nutricionales.</small>
                                  </div>
                                  <i class="fas fa-chevron-right ms-auto text-muted"></i>
                              </router-link>
                            </div>
                       </div>

                  </div>
               </div>
          </div>
      </div>
    </div>

    <div v-else class="text-center p-5">
      <p class="text-danger">Error al cargar la información.</p>
    </div>
  </main>
</template>

<style scoped>
.bg-light-subtle { background-color: #f8f9fa !important; }
.bg-success-subtle { background-color: #e8f5e9 !important; }
.bg-warning-subtle { background-color: #fff8e1 !important; }
.bg-info-subtle { background-color: #e3f2fd !important; }

.text-gradient {
    background: linear-gradient(90deg, #4CAF50, #2196F3);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
/* Colores de texto dinámicos */
.text-gradient-gold {
    background: linear-gradient(90deg, #FFD700, #FFA500);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.text-gradient-blue {
    background: linear-gradient(90deg, #00c6ff, #0072ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.text-gradient-green {
    background: linear-gradient(90deg, #4CAF50, #8BC34A);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.ls-1 { letter-spacing: 1px; }
.card-hover { transition: transform 0.3s ease, box-shadow 0.3s ease; }
.card-hover:hover { transform: translateY(-5px); box-shadow: 0 10px 25px rgba(0,0,0,0.08) !important; }
.icon-box { width: 64px; height: 64px; flex-shrink: 0; }
.action-card { background-color: #f8f9fa; border: 1px solid transparent; transition: all 0.2s ease; }
.action-card:hover { background-color: #fff; border-color: #e0e0e0; box-shadow: 0 4px 15px rgba(0,0,0,0.05); transform: translateY(-2px); }
.action-icon { width: 50px; height: 50px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.hover-scale:hover { transform: scale(1.05); }
.fade-in { animation: fadeIn 0.5s ease-in-out; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
</style>
