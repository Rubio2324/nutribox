<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail, hasRequiredMembership, isAdmin } from '@/utils/user'; 
import authService from '@/services/auth.service';
import { useRouter } from 'vue-router';

const userData = ref(null);
const isLoading = ref(true);
const router = useRouter();

const canSeeSummary = computed(() => hasRequiredMembership('Estandar'));
const isUserAdmin = computed(() => isAdmin());

const goToPlans = () => {
  authService.logout();
  router.push('/');
};

// --- LÓGICA VISUAL DE MEMBRESÍA (IGUAL AL DASHBOARD) ---
const planConfig = computed(() => {
    const tipo = userData.value?.membresia?.tipo || 'Free';
    switch (tipo) {
        case 'Premium':
            return { 
                icon: 'fa-crown', 
                cardClass: 'bg-dark text-white', 
                textClass: 'text-gradient-gold', 
                badgeClass: 'bg-warning text-dark',
                desc: 'Acceso total a todas las herramientas.'
            };
        case 'Estandar':
            return { 
                icon: 'fa-star', 
                cardClass: 'bg-white', 
                textClass: 'text-gradient-blue', 
                badgeClass: 'bg-info text-white',
                desc: 'Funciones esenciales activas.'
            };
        default: // Free
            return { 
                icon: 'fa-leaf', 
                cardClass: 'bg-white', 
                textClass: 'text-gradient-green', 
                badgeClass: 'bg-secondary text-white',
                desc: 'Funcionalidades básicas de exploración.'
            };
    }
});

const loadProfile = async () => {
    isLoading.value = true;
    const user = getUserDetail();
    if (!user) {
        authService.logout();
        return;
    }
    
    try {
        const freshDetail = await apiService.get('/users/' + user.id + '/detail');
        authService.saveUserDetail(freshDetail); 
        userData.value = freshDetail;
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message || 'No se pudo cargar el perfil', 'error');
        authService.logout();
    }
};

const showEditProfileModal = () => {
    Swal.fire("Próximamente", "La edición de perfil estará disponible en la siguiente actualización.", "info");
}

onMounted(() => {
    loadProfile();
});
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light-subtle">
        
        <div class="dashboard-header mb-5">
            <h1 class="h3 fw-bold text-dark mb-1">Configuración de Cuenta</h1>
            <p class="text-muted mb-0">Gestiona tu información personal y suscripción.</p>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
            <p class="mt-3 text-muted small">Cargando perfil...</p>
        </div>

        <div v-else-if="userData" class="row g-4">
            
            <div class="col-lg-5">
                <div class="card border-0 shadow-sm rounded-4 overflow-hidden h-100 card-hover">
                    <div class="card-header border-0 p-0 position-relative" style="height: 120px; background: linear-gradient(135deg, #4CAF50, #2196F3);">
                        <div class="position-absolute top-0 start-0 w-100 h-100 opacity-25" 
                             style="background-image: url('data:image/svg+xml,...'); background-size: cover;"></div>
                    </div>
                    
                    <div class="card-body text-center px-4 pb-5 mt-n5">
                        <div class="avatar-box position-relative d-inline-block mb-3">
                            <div class="rounded-circle bg-white p-1 shadow-sm">
                                <div class="rounded-circle bg-light d-flex align-items-center justify-content-center text-primary-nb" 
                                     style="width: 100px; height: 100px; font-size: 3rem;">
                                    {{ userData.nombre.charAt(0).toUpperCase() }}
                                </div>
                            </div>
                            <span class="position-absolute bottom-0 end-0 badge rounded-pill border border-white shadow-sm" 
                                  :class="isUserAdmin ? 'bg-danger' : 'bg-info text-dark'">
                                {{ isUserAdmin ? 'Admin' : 'Usuario' }}
                            </span>
                        </div>

                        <h3 class="fw-bold text-dark mb-1">{{ userData.nombre }}</h3>
                        <p class="text-muted mb-4">{{ userData.email }}</p>

                        <div class="d-flex justify-content-center gap-3 mb-4">
                            <div class="px-3 py-2 bg-light rounded-3 border">
                                <small class="d-block text-muted text-uppercase" style="font-size: 0.65rem; letter-spacing: 1px;">Hijos</small>
                                <span class="fw-bold fs-5">{{ userData.resumen.total_hijos }}</span>
                            </div>
                            <div class="px-3 py-2 bg-light rounded-3 border">
                                <small class="d-block text-muted text-uppercase" style="font-size: 0.65rem; letter-spacing: 1px;">Loncheras</small>
                                <span class="fw-bold fs-5">{{ userData.resumen.total_loncheras }}</span>
                            </div>
                        </div>

                        <button class="btn btn-outline-primary rounded-pill px-4 w-100 fw-bold" @click="showEditProfileModal">
                            <i class="fas fa-pen me-2"></i> Editar Perfil
                        </button>
                    </div>
                </div>
            </div>
            
            <div class="col-lg-7">
                <div class="d-flex flex-column gap-4 h-100">
                    
                    <div :class="['card', 'border-0', 'shadow-sm', 'rounded-4', 'overflow-hidden', planConfig.cardClass]">
                        <div class="card-body p-4 position-relative">
                             <div class="position-absolute top-50 end-0 translate-middle-y me-3 opacity-10">
                                <i :class="['fas', planConfig.icon, 'fa-6x']"></i>
                             </div>

                             <div class="d-flex justify-content-between align-items-start position-relative z-1">
                                <div>
                                    <small class="text-uppercase fw-bold opacity-75 ls-1">Membresía Actual</small>
                                    <h2 :class="['fw-bold', 'mb-1', 'mt-1', planConfig.textClass]">{{ userData.membresia.tipo }}</h2>
                                    <p class="small opacity-75 mb-0">{{ planConfig.desc }}</p>
                                </div>
                                <span :class="['badge', 'rounded-pill', 'px-3', 'py-2', planConfig.badgeClass]">Activa</span>
                             </div>
                        </div>
                    </div>

                    <div class="card border-0 shadow-sm rounded-4 flex-grow-1 bg-white">
                        <div class="card-header bg-white border-0 pt-4 px-4">
                            <h6 class="fw-bold text-dark mb-0">Límites de la Cuenta</h6>
                        </div>
                        <div class="card-body px-4 pt-2">
                            
                            <div class="mb-4">
                                <div class="d-flex justify-content-between align-items-end mb-2">
                                    <span class="text-muted small fw-bold"><i class="fas fa-map-marker-alt me-2"></i>Direcciones</span>
                                    <span class="fw-bold text-dark">
                                        {{ userData.resumen.total_direcciones }} / {{ userData.membresia.max_direcciones === 0 ? '∞' : userData.membresia.max_direcciones }}
                                    </span>
                                </div>
                                <div class="progress rounded-pill" style="height: 8px;">
                                    <div class="progress-bar bg-info" 
                                         role="progressbar" 
                                         :style="{ width: userData.membresia.max_direcciones > 0 ? (userData.resumen.total_direcciones / userData.membresia.max_direcciones * 100) + '%' : '0%' }">
                                    </div>
                                </div>
                                <small class="text-muted mt-1 d-block" style="font-size: 0.75rem;">
                                    {{ userData.membresia.max_direcciones > 0 ? 'Lugares de entrega registrados.' : 'Este plan no permite guardar direcciones.' }}
                                </small>
                            </div>

                            <div v-if="!isUserAdmin">
                                <router-link v-if="canSeeSummary" to="/direcciones" class="btn btn-light text-primary w-100 fw-bold rounded-pill py-2 border">
                                    Gestionar Direcciones
                                </router-link>
                                <button v-else @click="goToPlans" class="btn btn-warning text-dark w-100 fw-bold rounded-pill py-2 shadow-sm">
                                    <i class="fas fa-arrow-up me-2"></i> Actualizar Plan
                                </button>
                            </div>
                        </div>
                    </div>

                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.bg-light-subtle { background-color: #f8f9fa !important; }
.mt-n5 { margin-top: -3rem !important; }
.ls-1 { letter-spacing: 1px; }
.text-primary-nb { color: #4CAF50 !important; }
.bg-primary-nb { background-color: #4CAF50 !important; }

/* Gradientes para textos */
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

.card-hover { transition: transform 0.3s ease, box-shadow 0.3s ease; }
.card-hover:hover { transform: translateY(-5px); box-shadow: 0 10px 25px rgba(0,0,0,0.1) !important; }

.opacity-10 { opacity: 0.1; }
.avatar-box { z-index: 2; }
</style>
