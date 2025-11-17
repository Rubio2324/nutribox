import { createRouter, createWebHistory } from 'vue-router'
import { hasRequiredMembership, isAdmin, getUserDetail } from '@/utils/user';
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import DashboardView from '../views/DashboardView.vue'
import HijosView from '../views/HijosView.vue'
import LoncherasView from '../views/LoncherasView.vue'
import CrearLoncheraView from '../views/CrearLoncheraView.vue'
import DireccionesView from '../views/DireccionesView.vue'
import RestriccionesView from '../views/RestriccionesView.vue'
import AlimentosView from '../views/AlimentosView.vue'
import PerfilView from '../views/PerfilView.vue'
import EstadisticasView from '../views/EstadisticasView.vue'
import MenusView from '../views/MenusView.vue'
import AdminView from '../views/AdminView.vue'
import HomeView from '../views/HomeView.vue' // <-- AÑADIDO

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // ### INICIO DE LA MODIFICACIÓN ###
    // Rutas públicas
    { path: '/', name: 'home', component: HomeView }, // <-- Esta es ahora la página principal
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    
    // Rutas privadas (requieren autenticación)
    { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { requiresAuth: true } },
    { path: '/perfil', name: 'perfil', component: PerfilView, meta: { requiresAuth: true } },
    
    // Rutas Estandar
    { path: '/hijos', name: 'hijos', component: HijosView, meta: { requiresAuth: true, requiredMembership: 'Estandar' } },
    { path: '/direcciones', name: 'direcciones', component: DireccionesView, meta: { requiresAuth: true, requiredMembership: 'Estandar' } },
    { path: '/mis-loncheras', name: 'mis-loncheras', component: LoncherasView, meta: { requiresAuth: true, requiredMembership: 'Estandar' } },
    { path: '/estadisticas', name: 'estadisticas', component: EstadisticasView, meta: { requiresAuth: true, requiredMembership: 'Estandar' } },
    { path: '/alimentos', name: 'alimentos', component: AlimentosView, meta: { requiresAuth: true, requiredMembership: 'Estandar' } },

    // Ruta Premium
    { path: '/crear-lonchera', name: 'crear-lonchera', component: CrearLoncheraView, meta: { requiresAuth: true, requiredMembership: 'Premium' } },
    { path: '/restricciones', name: 'restricciones', component: RestriccionesView, meta: { requiresAuth: true, requiredMembership: 'Premium' } },

    // Ruta Básica (Free)
    { path: '/menus', name: 'menus', component: MenusView, meta: { requiresAuth: true } }, 
    
    // Ruta Admin
    { path: '/admin/foods', name: 'admin-foods', component: AdminView, meta: { requiresAuth: true, requiresAdmin: true } },

    // Redirección de rutas no encontradas
    { path: '/:pathMatch(.*)*', redirect: '/' } 
    // ### FIN DE LA MODIFICACIÓN ###
  ]
})

// Lógica de Guardia de Navegación (Autorización)
router.beforeEach((to, from, next) => {
  const isAuthenticated = !!localStorage.getItem('nutribox_token');
  const user = getUserDetail(); 

  // ### INICIO DE LA MODIFICACIÓN ###
  // 1. Si el usuario está logueado Y trata de ir a Home, Login o Register, redirigir a Dashboard
  if (isAuthenticated && (to.name === 'home' || to.name === 'login' || to.name === 'register')) {
    if (isAdmin()) {
      next({ name: 'admin-foods' }); // Admin al admin panel
    } else {
      next({ name: 'dashboard' }); // Usuarios al dashboard
    }
  
  // 2. Si el usuario NO está logueado Y trata de ir a una ruta protegida, redirigir a Login
  } else if (to.meta.requiresAuth && !isAuthenticated) {
    next({ name: 'login' });
  
  // 3. Si el usuario está logueado pero no es Admin, y trata de ir a ruta de Admin
  } else if (to.meta.requiresAdmin && (!user || !user.rol || user.rol.nombre !== 'Admin')) {
     console.error('Acceso denegado. Rol Admin requerido.');
     next({ name: 'dashboard' }); 
  
  // 4. Si el usuario está logueado pero no tiene la membresía, redirigir a Dashboard
  } else if (to.meta.requiredMembership && !hasRequiredMembership(to.meta.requiredMembership)) {
    console.error('Acceso denegado. Plan ' + to.meta.requiredMembership + ' requerido.');
    next({ name: 'dashboard' });
  
  // 5. En cualquier otro caso, permitir la navegación
  } else {
    next();
  }
  // ### FIN DE LA MODIFICACIÓN ###
});

export default router
