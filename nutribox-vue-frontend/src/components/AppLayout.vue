<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter, useRoute } from 'vue-router'; // Import useRoute
import authService from '@/services/auth.service';
import { isAdmin, hasRequiredMembership, getUserDetail } from '@/utils/user';

const router = useRouter();
const route = useRoute(); // Para cerrar menú al cambiar de ruta
const isUserAdmin = isAdmin();
const user = getUserDetail();

// Detección de móvil
const isMobile = ref(window.innerWidth <= 992);
const isSidebarOpen = ref(!isMobile.value); // En PC abierto, en Móvil cerrado

const canSeeEstandar = computed(() => hasRequiredMembership('Estandar'));
const canSeePremium = computed(() => hasRequiredMembership('Premium'));

const logout = () => { authService.logout(); router.push('/login'); };

const toggleSidebar = () => { isSidebarOpen.value = !isSidebarOpen.value; };

// Cerrar sidebar al hacer clic en el overlay (solo móvil)
const closeSidebarMobile = () => {
    if (isMobile.value) isSidebarOpen.value = false;
};

const planStyle = computed(() => {
    const tipo = user?.membresia?.tipo || 'Free';
    switch (tipo) {
        case 'Premium': return { icon: 'fa-crown', class: 'badge-premium', text: 'Premium' };
        case 'Estandar': return { icon: 'fa-star', class: 'badge-standard', text: 'Estándar' };
        default: return { icon: 'fa-leaf', class: 'badge-free', text: 'Básico' };
    }
});

const handleResize = () => {
    isMobile.value = window.innerWidth <= 992;
    if (!isMobile.value) isSidebarOpen.value = true; // En PC siempre visible por defecto
    else isSidebarOpen.value = false; // En móvil oculto por defecto
};

onMounted(() => {
    window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
    window.removeEventListener('resize', handleResize);
});

// Cerrar menú automáticamente al navegar en móvil
router.afterEach(() => {
    if (isMobile.value) isSidebarOpen.value = false;
});
</script>

<template>
  <div class="d-flex" id="wrapper">
    
    <div class="sidebar-overlay" 
         :class="{ 'show': isMobile && isSidebarOpen }" 
         @click="closeSidebarMobile">
    </div>

    <aside id="sidebar-wrapper" :class="{ 'mobile-open': isMobile && isSidebarOpen, 'desktop-closed': !isMobile && !isSidebarOpen }">
        <div class="sidebar-heading text-center py-4 border-bottom border-light">
             <router-link to="/dashboard" class="text-decoration-none d-flex align-items-center justify-content-center gap-2 logo-container">
                 <div class="logo-icon shadow-sm">
                    <i class="fas fa-leaf text-white"></i>
                 </div>
                 <span class="logo-text fw-bolder text-dark">NutriBox</span>
             </router-link>
        </div>
        
        <nav class="list-group list-group-flush px-3 py-3 flex-grow-1 gap-1 overflow-auto custom-scrollbar">
            <div v-if="!isUserAdmin">
                <router-link to="/dashboard" class="nav-item">
                    <i class="fas fa-th-large"></i> <span>Dashboard</span>
                </router-link>
                
                <div class="menu-label">Gestión</div>
                
                <router-link v-if="canSeeEstandar" to="/hijos" class="nav-item">
                    <i class="fas fa-child"></i> <span>Mis Hijos</span>
                </router-link>
                <router-link v-if="canSeePremium" to="/crear-lonchera" class="nav-item highlight-item">
                    <i class="fas fa-plus-circle"></i> <span>Crear Lonchera</span>
                </router-link>
                <router-link v-if="canSeeEstandar" to="/planeador" class="nav-item">
                    <i class="fas fa-calendar-alt"></i> <span>Planeador</span>
                </router-link>
                <router-link v-if="canSeeEstandar" to="/mis-loncheras" class="nav-item">
                    <i class="fas fa-clipboard-list"></i> <span>Historial</span>
                </router-link>

                <div class="menu-label">Explorar</div>

                <router-link to="/menus" class="nav-item">
                    <i class="fas fa-book-open"></i> <span>Recetario</span>
                </router-link>
                <router-link v-if="canSeeEstandar" to="/alimentos" class="nav-item">
                    <i class="fas fa-carrot"></i> <span>Alimentos</span>
                </router-link>
                 <router-link v-if="canSeeEstandar" to="/estadisticas" class="nav-item">
                    <i class="fas fa-chart-pie"></i> <span>Estadísticas</span>
                </router-link>
                 <router-link v-if="canSeePremium" to="/restricciones" class="nav-item">
                    <i class="fas fa-shield-alt"></i> <span>Restricciones</span>
                </router-link>
                 <router-link v-if="canSeeEstandar" to="/direcciones" class="nav-item">
                    <i class="fas fa-map-marker-alt"></i> <span>Direcciones</span>
                </router-link>
            </div>

            <div v-if="isUserAdmin">
                <div class="menu-label text-danger">Administración</div>
                <router-link to="/admin/foods" class="nav-item text-danger">
                    <i class="fas fa-cogs"></i> <span>Panel Admin</span>
                </router-link>
            </div>

            <div class="mt-auto pb-4 pt-3 border-top border-light">
                <router-link to="/perfil" class="nav-item">
                    <i class="fas fa-cog"></i> <span>Configuración</span>
                </router-link>
                <a href="#" @click.prevent="logout" class="nav-item text-danger mt-1">
                    <i class="fas fa-sign-out-alt"></i> <span>Cerrar Sesión</span>
                </a>
            </div>
        </nav>
    </aside>

    <div id="page-content-wrapper" :class="{ 'full-width': !isSidebarOpen && !isMobile }">
        
        <nav class="navbar navbar-expand-lg navbar-light bg-white-glass shadow-sm m-3 rounded-4 sticky-top z-3">
            <div class="container-fluid px-2">
                <button class="btn btn-icon btn-light rounded-circle shadow-sm me-3 border-0" @click="toggleSidebar">
                    <i class="fas fa-bars text-muted"></i>
                </button>
                
                <div class="d-flex flex-column justify-content-center">
                    <h6 class="m-0 fw-bold text-dark d-none d-sm-block" v-if="user">
                        Hola, <span class="text-primary-nb">{{ user.nombre.split(' ')[0] }}</span>
                    </h6>
                    <span class="logo-text fw-bold text-dark d-block d-sm-none text-primary-nb">NutriBox</span>
                </div>
                
                <div class="ms-auto d-flex align-items-center gap-2">
                    <div v-if="user && user.membresia" 
                         :class="['plan-badge', 'd-none', 'd-md-flex', 'align-items-center', 'gap-2', 'px-3', 'py-1', 'rounded-pill', planStyle.class]">
                        <i :class="['fas', planStyle.icon]"></i>
                        <span class="small fw-bold text-uppercase ls-1">{{ planStyle.text }}</span>
                    </div>
                    
                    <router-link to="/perfil" class="d-block text-decoration-none">
                        <div class="avatar-circle bg-gradient-primary text-white shadow-sm d-flex align-items-center justify-content-center fw-bold">
                            {{ user ? user.nombre.charAt(0).toUpperCase() : 'U' }}
                        </div>
                    </router-link>
                </div>
            </div>
        </nav>

        <div class="container-fluid px-3 px-md-4 pb-4 content-area">
            <slot />
        </div>
    </div>

  </div>
</template>

<style scoped>
/* --- LAYOUT SYSTEM --- */
#wrapper { overflow-x: hidden; width: 100%; min-height: 100vh; background-color: #f3f4f6; position: relative; }

/* Sidebar Base */
#sidebar-wrapper {
    width: 260px; height: 100vh; position: fixed; top: 0; left: 0; z-index: 1050;
    background: white; border-right: 1px solid rgba(0,0,0,0.05);
    display: flex; flex-direction: column;
    transition: transform 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
}

/* Lógica Desktop */
@media (min-width: 993px) {
    #sidebar-wrapper { transform: translateX(0); } /* Siempre visible */
    #sidebar-wrapper.desktop-closed { transform: translateX(-260px); } /* Oculto manualmente */
    
    #page-content-wrapper { margin-left: 260px; width: calc(100% - 260px); transition: margin-left 0.3s ease, width 0.3s ease; }
    #page-content-wrapper.full-width { margin-left: 0; width: 100%; }
    .sidebar-overlay { display: none; } /* No overlay en PC */
}

/* Lógica Mobile / Tablet */
@media (max-width: 992px) {
    #sidebar-wrapper { transform: translateX(-260px); box-shadow: 5px 0 20px rgba(0,0,0,0.1); } /* Oculto por defecto */
    #sidebar-wrapper.mobile-open { transform: translateX(0); } /* Desliza adentro */
    
    #page-content-wrapper { margin-left: 0; width: 100%; } /* Contenido siempre full width */
    
    /* Overlay Oscuro */
    .sidebar-overlay {
        position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
        background: rgba(0,0,0,0.4); z-index: 1040;
        opacity: 0; visibility: hidden; transition: all 0.3s ease;
        backdrop-filter: blur(2px);
    }
    .sidebar-overlay.show { opacity: 1; visibility: visible; }
}

/* --- ESTILOS VISUALES --- */
.logo-icon {
    width: 40px; height: 40px; border-radius: 12px;
    background: linear-gradient(135deg, #10b981, #059669);
    display: flex; align-items: center; justify-content: center; font-size: 1.2rem;
}
.logo-text { font-size: 1.4rem; letter-spacing: -0.5px; }

/* Scrollbar bonito para el menú */
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #e2e8f0; border-radius: 10px; }

/* Items de Menú */
.nav-item {
    display: flex; align-items: center; padding: 12px 20px;
    color: #64748b; text-decoration: none; font-weight: 500; font-size: 0.95rem;
    border-radius: 12px; margin-bottom: 2px; transition: all 0.2s ease;
}
.nav-item i { width: 24px; margin-right: 12px; text-align: center; transition: transform 0.2s; }

.nav-item:hover { background-color: #f0fdf4; color: #10b981; }
.nav-item:hover i { transform: scale(1.1); }

.nav-item.router-link-active { background-color: #10b981; color: white; box-shadow: 0 4px 12px rgba(16,185,129,0.3); }
.nav-item.highlight-item { color: #10b981; font-weight: 700; background-color: #ecfdf5; }

.menu-label { font-size: 0.7rem; text-transform: uppercase; color: #94a3b8; font-weight: 700; padding: 20px 20px 5px; letter-spacing: 1px; }

/* Header Glass */
.bg-white-glass {
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.6);
}
.btn-icon { width: 42px; height: 42px; display: flex; align-items: center; justify-content: center; transition: all 0.2s; }
.btn-icon:active { transform: scale(0.95); }

.avatar-circle {
    width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #4CAF50, #2196F3);
    display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 1rem; border: 2px solid white;
}

/* Badges */
.plan-badge { border: 1px solid transparent; }
.badge-premium { background-color: #212529; color: #FFD700; border-color: #FFD700; }
.badge-standard { background-color: #e3f2fd; color: #0284c7; border-color: #bae6fd; }
.badge-free { background-color: #dcfce7; color: #16a34a; border-color: #86efac; }

/* Content Area fix for mobile padding */
.content-area { min-height: calc(100vh - 100px); }
</style>
