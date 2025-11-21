<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import authService from '@/services/auth.service';
import { isAdmin, hasRequiredMembership, getUserDetail } from '@/utils/user';

const router = useRouter();
const isUserAdmin = isAdmin();
// En pantallas grandes empieza abierto (true), en pequeñas cerrado (false)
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

onMounted(() => {
    // Ajustar automáticamente si se redimensiona la ventana
    window.addEventListener('resize', () => {
        if (window.innerWidth <= 768) isSidebarOpen.value = false;
        else isSidebarOpen.value = true;
    });
});
</script>

<template>
  <div class="d-flex" id="wrapper" :class="{ 'toggled': !isSidebarOpen }">
    
    <aside id="sidebar-wrapper">
        <div class="sidebar-heading text-center py-3 text-primary-nb fs-4 fw-bold border-bottom bg-white">
             <span v-if="isSidebarOpen">🍃 NutriBox</span>
             <span v-else>🍃</span>
        </div>
        
        <nav class="list-group list-group-flush my-3">
            <router-link v-if="!isUserAdmin" to="/dashboard" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-home fa-fw me-2"></i> <span class="menu-text">Dashboard</span>
            </router-link>
            
            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/hijos" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-child fa-fw me-2"></i> <span class="menu-text">Mis Hijos</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeePremium" to="/crear-lonchera" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-plus-circle fa-fw me-2"></i> <span class="menu-text">Crear Lonchera</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/mis-loncheras" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-list fa-fw me-2"></i> <span class="menu-text">Mis Loncheras</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/direcciones" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-map-marker-alt fa-fw me-2"></i> <span class="menu-text">Direcciones</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeePremium" to="/restricciones" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-ban fa-fw me-2"></i> <span class="menu-text">Restricciones</span>
            </router-link>

            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/estadisticas" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-chart-line fa-fw me-2"></i> <span class="menu-text">Estadísticas</span>
            </router-link>
            
            <router-link v-if="!isUserAdmin && canSeeEstandar" to="/alimentos" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-utensils fa-fw me-2"></i> <span class="menu-text">Alimentos</span>
            </router-link>

            <router-link v-if="!isUserAdmin" to="/menus" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-book-open fa-fw me-2"></i> <span class="menu-text">Menús</span>
            </router-link>
            
            <div class="border-top my-2"></div>

            <router-link to="/perfil" class="list-group-item list-group-item-action border-0">
                <i class="fas fa-user-circle fa-fw me-2"></i> <span class="menu-text">Mi Perfil</span>
            </router-link>
            
            <router-link v-if="isUserAdmin" to="/admin/foods" class="list-group-item list-group-item-action border-0 text-danger">
                <i class="fas fa-cog fa-fw me-2"></i> <span class="menu-text">Admin Panel</span>
            </router-link>

            <a href="#" @click.prevent="logout" class="list-group-item list-group-item-action border-0 text-muted mt-auto">
                <i class="fas fa-sign-out-alt fa-fw me-2"></i> <span class="menu-text">Cerrar Sesión</span>
            </a>
        </nav>
    </aside>

    <div id="page-content-wrapper">
        <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm py-2 px-3 mb-4">
            <div class="d-flex align-items-center w-100">
                <button class="btn btn-light border me-3" @click="toggleSidebar">
                    <i class="fas fa-bars"></i>
                </button>
                
                <h6 class="m-0 text-muted" v-if="user">Hola, {{ user.nombre }}</h6>
                
                <div class="ms-auto">
                     <span class="badge bg-primary-nb" v-if="user && user.membresia">{{ user.membresia.tipo }}</span>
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
/* --- ESTRUCTURA GENERAL --- */
#wrapper {
    overflow-x: hidden;
    display: flex;
    width: 100%;
    min-height: 100vh;
}

/* --- SIDEBAR (Fija a la izquierda) --- */
#sidebar-wrapper {
    position: fixed;
    top: 0;
    left: 0; /* CORRECCIÓN: Siempre empieza en 0 */
    width: 16rem;
    height: 100vh;
    z-index: 1000;
    background-color: #fff;
    transition: margin-left 0.3s ease;
    overflow-y: auto;
    box-shadow: 4px 0 10px rgba(0,0,0,0.05);
    display: flex;
    flex-direction: column;
}

/* --- CONTENIDO (Empujado a la derecha) --- */
#page-content-wrapper {
    width: 100%;
    margin-left: 16rem; /* Deja espacio para el sidebar */
    transition: margin-left 0.3s ease;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    background-color: #f8f9fa;
}

/* --- ESTADOS (ABIERTO / CERRADO) --- */

/* Estado: CERRADO (Toggled) */
#wrapper.toggled #sidebar-wrapper {
    margin-left: -16rem; /* Se esconde a la izquierda */
}

#wrapper.toggled #page-content-wrapper {
    margin-left: 0; /* El contenido ocupa todo el ancho */
}

/* --- ESTILOS DE LA LISTA --- */
.sidebar-heading {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.list-group-item {
    padding: 0.75rem 1.25rem;
    font-size: 0.95rem;
    color: #495057;
    transition: all 0.2s;
    white-space: nowrap; /* Evita que el texto se rompa al cerrar */
}

.list-group-item:hover {
    background-color: #f8f9fa !important;
    color: var(--primary) !important;
    padding-left: 1.5rem; /* Efecto de movimiento */
}

.router-link-active {
    color: var(--primary) !important;
    background-color: #e8f5e9 !important;
    border-right: 4px solid var(--primary) !important;
    font-weight: 600;
}

/* Ocultar texto si el sidebar está cerrándose (opcional, aquí usamos margin) */
#wrapper.toggled .menu-text {
    display: none;
}

/* --- RESPONSIVE (Móvil) --- */
@media (max-width: 768px) {
    /* En móvil, el estado "normal" es cerrado (margin-left 0 para content) */
    #sidebar-wrapper {
        margin-left: -16rem;
    }
    #page-content-wrapper {
        margin-left: 0;
    }
    
    /* Cuando "toggled" está activo en móvil, significa ABIERTO (al revés que en desktop) */
    #wrapper.toggled #sidebar-wrapper {
        margin-left: 0;
        box-shadow: 0 0 20px rgba(0,0,0,0.5); /* Sombra más fuerte para destacar */
    }
    
    /* El contenido NO se empuja en móvil, el menú flota encima (Overlay) */
    #wrapper.toggled #page-content-wrapper {
        margin-left: 0; 
    }
}
</style>
