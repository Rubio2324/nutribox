<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import authService from '@/services/auth.service';
import { isAdmin, hasRequiredMembership, getUserDetail } from '@/utils/user';

const router = useRouter();
const isUserAdmin = isAdmin();
const isSidebarOpen = ref(window.innerWidth > 768); 
const user = getUserDetail();

const canSeeEstandar = computed(() => hasRequiredMembership('Estandar'));
const canSeePremium = computed(() => hasRequiredMembership('Premium'));

const logout = () => {
  authService.logout();
  router.push('/login');
};

const toggleSidebar = () => {
  isSidebarOpen.value = !isSidebarOpen.value;
};

// --- LÓGICA DE ESTILO DEL PLAN ---
const planStyle = computed(() => {
    const tipo = user?.membresia?.tipo || 'Free';
    switch (tipo) {
        case 'Premium':
            return { icon: 'fa-crown', class: 'badge-premium', text: 'Premium' };
        case 'Estandar':
            return { icon: 'fa-star', class: 'badge-standard', text: 'Estándar' };
        default:
            return { icon: 'fa-leaf', class: 'badge-free', text: 'Básico' };
    }
});

onMounted(() => {
    window.addEventListener('resize', () => {
        if (window.innerWidth <= 768) isSidebarOpen.value = false;
        else isSidebarOpen.value = true;
    });
});
</script>

<template>
  <div class="d-flex" id="wrapper" :class="{ 'toggled': !isSidebarOpen }">
    
    <aside id="sidebar-wrapper">
        <div class="sidebar-heading text-center py-4">
             <router-link to="/dashboard" class="text-decoration-none d-flex align-items-center justify-content-center gap-2 logo-container">
                 <div class="logo-icon bg-success text-white rounded-circle shadow-sm d-flex align-items-center justify-content-center">
                    <i class="fas fa-leaf"></i>
                 </div>
                 <span class="logo-text fw-bold text-dark" v-if="isSidebarOpen">NutriBox</span>
             </router-link>
        </div>
        
        <nav class="list-group list-group-flush my-3 px-3 flex-grow-1">
            <router-link v-if="!isUserAdmin" to="/dashboard" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-home fa-fw me-2"></i> <span class="menu-text">Dashboard</span>
            </router-link>
            
            <div class="menu-divider text-muted small text-uppercase mt-3 mb-2 ps-3" v-if="isSidebarOpen && !isUserAdmin">Gestión</div>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/hijos" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-child fa-fw me-2"></i> <span class="menu-text">Mis Hijos</span>
            </router-link>

                        <router-link v-if="!isUserAdmin && canSeePremium" to="/crear-lonchera" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-plus-circle fa-fw me-2"></i> <span class="menu-text">Crear Lonchera</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/planeador" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-calendar-alt fa-fw me-2"></i> <span class="menu-text">Planeador Semanal</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/mis-loncheras" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-list fa-fw me-2"></i> <span class="menu-text">Mis Loncheras</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/direcciones" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-map-marker-alt fa-fw me-2"></i> <span class="menu-text">Direcciones</span>
            </router-link>
            
            <div class="menu-divider text-muted small text-uppercase mt-3 mb-2 ps-3" v-if="isSidebarOpen && !isUserAdmin">Explorar</div>

            <router-link v-if="!isUserAdmin && canSeePremium" to="/restricciones" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-shield-alt fa-fw me-2"></i> <span class="menu-text">Restricciones</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/estadisticas" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-chart-pie fa-fw me-2"></i> <span class="menu-text">Estadísticas</span>
            </router-link>
            
            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/alimentos" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-carrot fa-fw me-2"></i> <span class="menu-text">Alimentos</span>
            </router-link>

            <router-link v-if="!isUserAdmin" to="/menus" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-book-open fa-fw me-2"></i> <span class="menu-text">Recetario</span>
            </router-link>
            
            <div class="border-top my-3"></div>

            <router-link to="/perfil" class="list-group-item list-group-item-action rounded-3 mb-1">
                <i class="fas fa-user-cog fa-fw me-2"></i> <span class="menu-text">Configuración</span>
            </router-link>
            
            <router-link v-if="isUserAdmin" to="/admin/foods" class="list-group-item list-group-item-action rounded-3 mb-1 text-danger">
                <i class="fas fa-cogs fa-fw me-2"></i> <span class="menu-text">Admin Panel</span>
            </router-link>

            <a href="#" @click.prevent="logout" class="list-group-item list-group-item-action rounded-3 mb-1 text-muted mt-2 mb-4">
                <i class="fas fa-sign-out-alt fa-fw me-2"></i> <span class="menu-text">Salir</span>
            </a>
        </nav>
    </aside>

    <div id="page-content-wrapper">
        
        <nav class="navbar navbar-expand-lg navbar-light bg-white-glass shadow-sm m-3 rounded-4 sticky-top">
            <div class="container-fluid px-2">
                <button class="btn btn-icon btn-light rounded-circle shadow-sm me-3" @click="toggleSidebar">
                    <i class="fas fa-bars text-muted"></i>
                </button>
                
                <div class="d-flex flex-column justify-content-center">
                    <h6 class="m-0 fw-bold text-dark" v-if="user">
                        Hola, <span class="text-primary-nb">{{ user.nombre.split(' ')[0] }}</span>
                    </h6>
                    <small class="text-muted" style="font-size: 0.7rem;">Bienvenido de nuevo</small>
                </div>
                
                <div class="ms-auto d-flex align-items-center gap-3">
                    <div v-if="user && user.membresia" 
                         :class="['plan-badge', 'd-none', 'd-md-flex', 'align-items-center', 'gap-2', 'px-3', 'py-1', 'rounded-pill', planStyle.class]">
                        <i :class="['fas', planStyle.icon]"></i>
                        <span class="small fw-bold text-uppercase ls-1">{{ planStyle.text }}</span>
                    </div>
                    <div class="vr d-none d-md-block mx-1"></div>
                    <router-link to="/perfil" class="d-block text-decoration-none">
                        <div class="avatar-circle bg-gradient-primary text-white shadow-sm d-flex align-items-center justify-content-center fw-bold">
                            {{ user ? user.nombre.charAt(0).toUpperCase() : 'U' }}
                        </div>
                    </router-link>
                </div>
            </div>
        </nav>

        <div class="container-fluid px-4 pb-4">
            <slot />
        </div>
    </div>

  </div>
</template>

<style scoped>
/* --- COLORES & VARIABLES --- */
.bg-primary-nb { background-color: #4CAF50 !important; }
.text-primary-nb { color: #4CAF50 !important; }

/* --- LAYOUT --- */
#wrapper { overflow-x: hidden; width: 100%; min-height: 100vh; background-color: #f3f4f6; }

/* --- SIDEBAR --- */
#sidebar-wrapper {
    position: fixed; top: 0; left: 0; width: 17rem; height: 100vh;
    z-index: 1000; background-color: #fff; transition: margin-left 0.3s ease;
    border-right: 1px solid rgba(0,0,0,0.05);
    display: flex; flex-direction: column;
    overflow-y: auto; /* <--- ESTO HABILITA EL SCROLL */
}

/* Ocultar scrollbar en sidebar para estética (Chrome/Safari) */
#sidebar-wrapper::-webkit-scrollbar { width: 4px; }
#sidebar-wrapper::-webkit-scrollbar-thumb { background: #e0e0e0; border-radius: 4px; }
#sidebar-wrapper::-webkit-scrollbar-track { background: transparent; }

.logo-icon { width: 40px; height: 40px; font-size: 1.2rem; flex-shrink: 0; }
.logo-text { font-size: 1.3rem; letter-spacing: -0.5px; }
.list-group-item {
    border: none; padding: 0.8rem 1rem; color: #6c757d; font-weight: 500; font-size: 0.95rem; transition: all 0.2s;
}
.list-group-item:hover { background-color: #f8f9fa; color: #4CAF50; transform: translateX(5px); }
.router-link-active { background-color: #e8f5e9 !important; color: #4CAF50 !important; font-weight: 700; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }
.menu-divider { font-size: 0.75rem; letter-spacing: 1px; font-weight: 700; opacity: 0.6; }

/* --- CONTENT --- */
#page-content-wrapper { width: 100%; margin-left: 17rem; transition: margin-left 0.3s ease; }

/* --- HEADER NAVBAR --- */
.bg-white-glass {
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.5);
}
.btn-icon { width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; transition: all 0.2s; }
.btn-icon:hover { background-color: #e9ecef; transform: rotate(90deg); }

/* --- AVATAR --- */
.avatar-circle {
    width: 40px; height: 40px; font-size: 1.1rem; cursor: pointer; transition: transform 0.2s;
    border-radius: 50%;
    background: linear-gradient(135deg, #4CAF50, #2196F3);
}
.avatar-circle:hover { transform: scale(1.1); box-shadow: 0 4px 10px rgba(76, 175, 80, 0.4); }

/* --- BADGES DE PLAN --- */
.plan-badge { border: 1px solid transparent; }
.badge-premium { background-color: #212529; color: #FFD700; border-color: #FFD700; box-shadow: 0 4px 10px rgba(0,0,0,0.2); }
.badge-standard { background-color: #e3f2fd; color: #1976D2; border-color: #bbdefb; }
.badge-free { background-color: #e8f5e9; color: #388E3C; border-color: #c8e6c9; }
.ls-1 { letter-spacing: 0.5px; }

/* --- TOGGLE STATES --- */
#wrapper.toggled #sidebar-wrapper { margin-left: -17rem; }
#wrapper.toggled #page-content-wrapper { margin-left: 0; }

@media (max-width: 768px) {
    #sidebar-wrapper { margin-left: -17rem; }
    #page-content-wrapper { margin-left: 0; }
    #wrapper.toggled #sidebar-wrapper { margin-left: 0; box-shadow: 0 0 100px rgba(0,0,0,0.5); }
}
</style>

