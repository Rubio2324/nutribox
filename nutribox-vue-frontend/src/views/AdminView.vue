<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { isAdmin, getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';

// --- ESTADO GLOBAL ---
const activeTab = ref('users'); 
const users = ref([]);
const memberships = ref([]);
const foods = ref([]);
const predeterminedMenus = ref([]);
const orders = ref([]);

const isLoadingUsers = ref(false);
const isLoadingFoods = ref(false);
const isLoadingMenus = ref(false);
const isLoadingOrders = ref(false);

// --- VARIABLES DE BÚSQUEDA Y FILTROS ---
// Usuarios
const searchUser = ref('');
const filterRole = ref('');

// Alimentos
const searchFood = ref('');

// Menús
const searchMenu = ref('');

// Pedidos
const orderFilter = ref('Confirmada'); // Filtro API (Estado)
const searchOrderUser = ref('');       // Filtro Local (Nombre Padre)
const filterOrderDate = ref('');       // Filtro Local (Fecha)

const isUserAdmin = computed(() => isAdmin());
const currentUser = getUserDetail(); 

// --- COMPUTED PROPERTIES (FILTROS EN TIEMPO REAL) ---

const filteredUsers = computed(() => {
    return users.value.filter(user => {
        const matchesSearch = (
            user.nombre.toLowerCase().includes(searchUser.value.toLowerCase()) ||
            user.email.toLowerCase().includes(searchUser.value.toLowerCase())
        );
        const matchesRole = filterRole.value ? (
            filterRole.value === 'Admin' ? (user.rol?.nombre === 'Admin' || user.rol_id === 2) :
            filterRole.value === 'Usuario' ? (user.rol?.nombre !== 'Admin' && user.rol_id !== 2) : true
        ) : true;
        return matchesSearch && matchesRole;
    });
});

const filteredFoods = computed(() => {
    if (!searchFood.value) return foods.value;
    return foods.value.filter(f => f.nombre.toLowerCase().includes(searchFood.value.toLowerCase()));
});

const filteredMenus = computed(() => {
    if (!searchMenu.value) return predeterminedMenus.value;
    return predeterminedMenus.value.filter(m => m.nombre.toLowerCase().includes(searchMenu.value.toLowerCase()));
});

const filteredOrders = computed(() => {
    return orders.value.filter(o => {
        const matchesName = (
            o.padre_nombre.toLowerCase().includes(searchOrderUser.value.toLowerCase())
        );
        const matchesDate = filterOrderDate.value ? o.fecha === filterOrderDate.value : true;
        return matchesName && matchesDate;
    });
});

// --- HELPERS ---
function formatCurrency(value) {
    const numberValue = Number(value);
    if (isNaN(numberValue)) return '$ 0';
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0, maximumFractionDigits: 0 }).format(numberValue);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-CO', { year: 'numeric', month: 'short', day: 'numeric', timeZone: 'UTC' });
}

const handleImageError = (event) => { event.target.src = 'https://via.placeholder.com/50?text=Sin+Img'; };

// ==========================================
// 1. LOGICA DE USUARIOS
// ==========================================
async function loadMemberships() { try { memberships.value = await apiService.get('/users/membresias/list'); } catch (e) {} }

async function loadUsers() {
    isLoadingUsers.value = true;
    try { users.value = await apiService.get('/users'); isLoadingUsers.value = false; } catch (e) { isLoadingUsers.value = false; }
}

async function updateUserPlan(user, newMembresiaId) {
    if (user.membresia_id === newMembresiaId) return;
    if ((await Swal.fire({ title: '¿Actualizar Plan?', icon: 'question', showCancelButton: true, confirmButtonText: 'Sí' })).isConfirmed) {
        await apiService.patch('/users/' + user.id, { membresia_id: newMembresiaId }); loadUsers();
    } else { loadUsers(); }
}

async function toggleUserStatus(user) {
    if (user.id === currentUser.id) return Swal.fire('Error', 'No puedes desactivarte a ti mismo', 'error');
    await apiService.updateUser(user.id, { activo: !user.activo }); loadUsers();
}

async function changeUserRole(user) {
    if (user.id === currentUser.id) return Swal.fire('Error', 'No puedes cambiar tu propio rol', 'error');
    const newRole = (user.rol_id === 2 || user.rol?.nombre === 'Admin') ? 1 : 2;
    if ((await Swal.fire({ title: '¿Cambiar Rol?', icon: 'warning', showCancelButton: true, confirmButtonText: 'Sí' })).isConfirmed) {
        await apiService.patch('/users/' + user.id, { rol_id: newRole }); loadUsers();
    }
}

async function deleteUserPermanently(user) {
    if (user.id === currentUser.id) return;
    if ((await Swal.fire({ title: '¿Borrar Definitivamente?', icon: 'error', showCancelButton: true, confirmButtonColor: '#d33', confirmButtonText: 'Borrar' })).isConfirmed) {
        await apiService.deleteUserHard(user.id); loadUsers();
    }
}

// ==========================================
// 2. LOGICA DE ALIMENTOS
// ==========================================
async function loadFoods() {
    isLoadingFoods.value = true;
    try { foods.value = await apiService.get('/foods?only_active=all'); isLoadingFoods.value = false; } catch (e) { isLoadingFoods.value = false; }
}

const showAddFoodModal = async () => {
    const { value } = await Swal.fire({
        title: "Nuevo Alimento",
        html: `
            <input id="swal-nombre" class="form-control mb-2" placeholder="Nombre">
            <input id="swal-kcal" type="number" class="form-control mb-2" placeholder="Kcal">
            <input id="swal-prot" type="number" class="form-control mb-2" placeholder="Proteínas (g)">
            <input id="swal-carb" type="number" class="form-control mb-2" placeholder="Carbos (g)">
            <input id="swal-costo" type="number" class="form-control mb-2" placeholder="Costo">
            <input id="swal-img" class="form-control" placeholder="URL Imagen (Opcional)">
        `,
        showCancelButton: true,
        confirmButtonText: 'Guardar',
        preConfirm: () => {
            return {
                nombre: document.getElementById('swal-nombre').value,
                kcal: parseFloat(document.getElementById('swal-kcal').value),
                proteinas: parseFloat(document.getElementById('swal-prot').value),
                carbos: parseFloat(document.getElementById('swal-carb').value),
                costo: parseFloat(document.getElementById('swal-costo').value),
                imagen_url: document.getElementById('swal-img').value || null,
                activo: true
            }
        }
    });
    if (value) {
        try { await apiService.post('/foods', value); Swal.fire('Éxito', 'Alimento creado', 'success'); loadFoods(); }
        catch(e) { Swal.fire('Error', e.message, 'error'); }
    }
}

const showEditFoodModal = async (f) => {
    const { value } = await Swal.fire({
        title: "Editar Alimento",
        html: `
            <label class="text-start w-100">Nombre</label><input id="swal-nombre" class="form-control mb-2" value="${f.nombre}">
            <label class="text-start w-100">Kcal</label><input id="swal-kcal" type="number" class="form-control mb-2" value="${f.kcal}">
            <label class="text-start w-100">Proteínas</label><input id="swal-prot" type="number" class="form-control mb-2" value="${f.proteinas}">
            <label class="text-start w-100">Carbos</label><input id="swal-carb" type="number" class="form-control mb-2" value="${f.carbos}">
            <label class="text-start w-100">Costo</label><input id="swal-costo" type="number" class="form-control mb-2" value="${f.costo}">
            <label class="text-start w-100">Imagen</label><input id="swal-img" class="form-control" value="${f.imagen_url || ''}">
        `,
        showCancelButton: true,
        confirmButtonText: 'Actualizar',
        preConfirm: () => {
            return {
                nombre: document.getElementById('swal-nombre').value,
                kcal: parseFloat(document.getElementById('swal-kcal').value),
                proteinas: parseFloat(document.getElementById('swal-prot').value),
                carbos: parseFloat(document.getElementById('swal-carb').value),
                costo: parseFloat(document.getElementById('swal-costo').value),
                imagen_url: document.getElementById('swal-img').value || null
            }
        }
    });
    if (value) { await apiService.patch('/foods/' + f.id, value); loadFoods(); }
}

const toggleFoodStatus = async (f) => { await apiService.patch('/foods/' + f.id, { activo: !f.activo }); loadFoods(); }

const deleteFoodPermanently = async (f) => {
    if ((await Swal.fire({ title: '¿Borrar?', text: 'Se eliminará de la BD', icon: 'error', showCancelButton: true, confirmButtonColor: '#d33' })).isConfirmed) {
        await apiService.deleteFoodHard(f.id); loadFoods();
    }
}

// ==========================================
// 3. LOGICA DE MENUS
// ==========================================
async function loadPredeterminedMenus() {
    isLoadingMenus.value = true;
    try { predeterminedMenus.value = await apiService.getMenus(); isLoadingMenus.value = false; } catch (e) { isLoadingMenus.value = false; }
}

const showAddMenuModal = async () => {
    const { value } = await Swal.fire({
        title: "Crear Menú",
        html: `
            <input id="menu-nombre" class="form-control mb-2" placeholder="Nombre (Ej: Lunes Fit)">
            <textarea id="menu-desc" class="form-control mb-2" placeholder="Descripción"></textarea>
            <input id="menu-img" class="form-control" placeholder="URL Imagen">
        `,
        showCancelButton: true,
        confirmButtonText: 'Crear',
        preConfirm: () => {
            const nombre = document.getElementById('menu-nombre').value;
            if (!nombre) Swal.showValidationMessage('Nombre requerido');
            return {
                nombre: nombre,
                descripcion: document.getElementById('menu-desc').value,
                imagen_url: document.getElementById('menu-img').value
            }
        }
    });

    if (value) {
        try {
            await apiService.createMenu(value);
            Swal.fire('Creado', 'Menú creado correctamente', 'success');
            loadPredeterminedMenus();
        } catch (error) {
            Swal.fire('Error', error.message, 'error');
        }
    }
};

const showEditMenuModal = async (menu) => {
    const { value } = await Swal.fire({
        title: "Editar Info Menú",
        html: `
            <label class="w-100 text-start">Nombre</label><input id="edit-menu-nombre" class="form-control mb-2" value="${menu.nombre}">
            <label class="w-100 text-start">Descripción</label><textarea id="edit-menu-desc" class="form-control mb-2">${menu.descripcion || ''}</textarea>
            <label class="w-100 text-start">URL Imagen</label><input id="edit-menu-img" class="form-control" value="${menu.imagen_url || ''}">
        `,
        showCancelButton: true,
        confirmButtonText: 'Guardar',
        preConfirm: () => {
            return {
                nombre: document.getElementById('edit-menu-nombre').value,
                descripcion: document.getElementById('edit-menu-desc').value,
                imagen_url: document.getElementById('edit-menu-img').value
            }
        }
    });

    if (value) {
        await apiService.updateMenu(menu.id, value);
        loadPredeterminedMenus();
    }
};

const showEditMenuItems = async (menu) => {
    if (foods.value.length === 0) await loadFoods();
    
    const updateSwalContent = async (currentMenuId) => {
        const menuDetail = await apiService.getMenuDetail(currentMenuId);
        let itemsHtml = '<ul class="list-group mb-3">';
        if (menuDetail.items.length === 0) itemsHtml += '<li class="list-group-item text-muted text-center">Sin alimentos</li>';
        else {
            menuDetail.items.forEach(item => {
                itemsHtml += `
                    <li class="list-group-item d-flex justify-content-between align-items-center">
                        <span>${item.alimento?.nombre} (x${item.cantidad})</span>
                        <button class="btn btn-sm btn-outline-danger btn-delete-item" data-id="${item.alimento_id}"><i class="fas fa-trash"></i></button>
                    </li>`;
            });
        }
        itemsHtml += '</ul>';
        
        const foodOptions = foods.value.filter(f => f.activo).map(f => `<option value="${f.id}">${f.nombre}</option>`).join('');
        
        Swal.getHtmlContainer().innerHTML = `
            <div class="text-start">
                <h6>Alimentos en el menú:</h6>${itemsHtml}<hr>
                <h6>Agregar Alimento:</h6>
                <div class="d-flex gap-2">
                    <select id="add-food-id" class="form-select"><option value="">Seleccionar...</option>${foodOptions}</select>
                    <input id="add-food-qty" type="number" class="form-control" value="1" style="width: 80px;">
                    <button id="btn-add-item" class="btn btn-success"><i class="fas fa-plus"></i></button>
                </div>
            </div>
        `;
        
        // Re-bind events
        document.getElementById('btn-add-item').onclick = async () => {
            const fid = document.getElementById('add-food-id').value;
            const qty = document.getElementById('add-food-qty').value;
            if(fid) {
                try { await apiService.addMenuItem(currentMenuId, { alimento_id: parseInt(fid), cantidad: parseInt(qty) }); await updateSwalContent(currentMenuId); }
                catch(e) { Swal.showValidationMessage(e.message); }
            }
        };
        document.querySelectorAll('.btn-delete-item').forEach(btn => {
            btn.onclick = async () => { try { await apiService.removeMenuItem(currentMenuId, btn.getAttribute('data-id')); await updateSwalContent(currentMenuId); } catch(e){ Swal.showValidationMessage(e.message); } }
        });
    };

    await Swal.fire({
        title: `Ingredientes: ${menu.nombre}`,
        html: 'Cargando...',
        showConfirmButton: false,
        showCloseButton: true,
        width: 600,
        didOpen: () => updateSwalContent(menu.id),
        willClose: () => loadPredeterminedMenus()
    });
};

const deleteMenu = async (menu) => {
    if ((await Swal.fire({ title: '¿Borrar Menú?', icon: 'warning', showCancelButton: true, confirmButtonColor: '#d33' })).isConfirmed) {
        await apiService.deleteMenu(menu.id);
        loadPredeterminedMenus();
    }
}

// ==========================================
// 4. LOGICA DE PEDIDOS
// ==========================================
async function loadOrders() {
    isLoadingOrders.value = true;
    try {
        // Carga desde API usando el filtro de Estado
        const status = orderFilter.value === 'Todas' ? null : orderFilter.value;
        orders.value = await apiService.getAdminLunchboxes(status);
        isLoadingOrders.value = false;
    } catch (error) { isLoadingOrders.value = false; }
}

const showOrderDetail = (order) => {
    const itemsHtml = order.items_detalle.map(i => `<li>${i}</li>`).join('');
    Swal.fire({
        title: `Pedido #${order.id}`,
        html: `
            <div class="text-start">
                <p><strong>Cliente:</strong> ${order.padre_nombre}</p>
                <p><strong>Hijo:</strong> ${order.hijo_nombre}</p>
                <p class="alert alert-info p-1"><small><i class="fas fa-map-marker-alt"></i> <strong>Dirección:</strong> ${order.direccion_entrega}</small></p>
                <hr>
                <ul>${itemsHtml}</ul>
                <p class="text-end"><strong>Total: ${formatCurrency(order.costo_total)}</strong></p>
            </div>
        `
    });
}

onMounted(async () => {
    if (!isUserAdmin.value) { Swal.fire('Acceso Denegado', '', 'error'); authService.logout(); return; }
    await loadMemberships();
    loadUsers();
    loadFoods();
    loadPredeterminedMenus();
    loadOrders();
});
</script>

<template>
  <main class="flex-grow-1 p-4 bg-light">
      <div class="dashboard-header mb-4 d-flex justify-content-between align-items-center">
          <div><h1 class="h3 text-danger fw-bold">Panel de Administración</h1><p class="text-muted">Gestión integral.</p></div>
      </div>

      <ul class="nav nav-tabs mb-4">
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'users' }" href="#" @click.prevent="activeTab = 'users'"><i class="fas fa-users me-2"></i> Usuarios</a></li>
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'foods' }" href="#" @click.prevent="activeTab = 'foods'"><i class="fas fa-utensils me-2"></i> Alimentos</a></li>
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'menus' }" href="#" @click.prevent="activeTab = 'menus'"><i class="fas fa-book-open me-2"></i> Menús</a></li>
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'orders' }" href="#" @click.prevent="activeTab = 'orders'"><i class="fas fa-clipboard-list me-2"></i> Pedidos</a></li>
      </ul>

      <div v-if="activeTab === 'users'" class="card p-4 card-shadow">
          <div class="d-flex justify-content-between align-items-center mb-4">
              <h5 class="fw-bold">Cuentas Registradas</h5>
              <button class="btn btn-sm btn-outline-primary" @click="loadUsers"><i class="fas fa-sync-alt"></i> Refrescar</button>
          </div>

          <div class="row g-2 mb-3">
            <div class="col-md-8">
                <div class="input-group">
                    <span class="input-group-text bg-white border-end-0"><i class="fas fa-search text-muted"></i></span>
                    <input type="text" class="form-control border-start-0" placeholder="Buscar por nombre o email..." v-model="searchUser">
                </div>
            </div>
            <div class="col-md-4">
                <select class="form-select" v-model="filterRole">
                    <option value="">Todos los Roles</option>
                    <option value="Admin">Solo Admins</option>
                    <option value="Usuario">Solo Usuarios</option>
                </select>
            </div>
          </div>

          <div class="table-responsive">
              <table class="table table-hover align-middle">
                  <thead class="table-light"><tr><th>ID</th><th>Nombre</th><th>Email</th><th>Rol</th><th>Estado</th><th>Membresía</th><th>Acciones</th></tr></thead>
                  <tbody>
                      <tr v-for="user in filteredUsers" :key="user.id">
                          <td>#{{ user.id }}</td>
                          <td><div class="fw-bold">{{ user.nombre }}</div></td>
                          <td>{{ user.email }}</td>
                          <td><span :class="['badge', (user.rol?.nombre === 'Admin' || user.rol_id === 2) ? 'bg-danger' : 'bg-secondary']">{{ user.rol?.nombre || (user.rol_id === 2 ? 'Admin' : 'Usuario') }}</span></td>
                          <td><span :class="['badge', user.activo ? 'bg-success' : 'bg-secondary']">{{ user.activo ? 'Activo' : 'Inactivo' }}</span></td>
                          <td><select class="form-select form-select-sm" style="min-width: 120px;" :value="user.membresia_id" @change="updateUserPlan(user, parseInt($event.target.value))"><option v-for="m in memberships" :key="m.id" :value="m.id">{{ m.tipo }}</option></select></td>
                          <td>
                              <button :class="['btn', 'btn-sm', 'me-1', (user.rol_id === 2 || user.rol?.nombre === 'Admin') ? 'btn-outline-danger' : 'btn-outline-primary']" @click="changeUserRole(user)" :title="(user.rol_id === 2) ? 'Degradar' : 'Promover'"><i :class="['fas', (user.rol_id === 2) ? 'fa-user-minus' : 'fa-user-shield']"></i></button>
                              <button :class="['btn', 'btn-sm', 'me-1', user.activo ? 'btn-outline-warning' : 'btn-outline-success']" @click="toggleUserStatus(user)" :title="user.activo ? 'Desactivar' : 'Activar'"><i :class="['fas', user.activo ? 'fa-ban' : 'fa-check']"></i></button>
                              <button class="btn btn-sm btn-outline-danger" @click="deleteUserPermanently(user)" title="Eliminar"><i class="fas fa-trash"></i></button>
                          </td>
                      </tr>
                      <tr v-if="filteredUsers.length === 0"><td colspan="7" class="text-center text-muted p-4">No se encontraron usuarios.</td></tr>
                  </tbody>
              </table>
          </div>
      </div>

      <div v-if="activeTab === 'foods'" class="card p-4 card-shadow">
          <div class="d-flex justify-content-between align-items-center mb-4">
             <h5 class="fw-bold">Catálogo de Alimentos</h5>
             <button class="btn btn-success" @click="showAddFoodModal"><i class="fas fa-plus me-1"></i> Agregar</button>
          </div>

          <div class="mb-3">
             <div class="input-group">
                 <span class="input-group-text bg-white border-end-0"><i class="fas fa-search text-muted"></i></span>
                 <input type="text" class="form-control border-start-0" placeholder="Buscar alimento..." v-model="searchFood">
             </div>
          </div>

           <div class="table-responsive">
              <table class="table table-hover align-middle">
                  <thead class="table-light"><tr><th style="width: 80px;">Imagen</th><th>Nombre</th><th>Kcal</th><th>Prot. (g)</th><th>Carb. (g)</th><th>Costo</th><th>Estado</th><th>Acciones</th></tr></thead>
                  <tbody>
                      <tr v-for="food in filteredFoods" :key="food.id">
                          <td><img :src="food.imagen_url || 'https://via.placeholder.com/50'" @error="handleImageError" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;"></td>
                          <td><div class="fw-bold">{{ food.nombre }}</div></td>
                          <td>{{ food.kcal }} kcal</td><td>{{ food.proteinas }} g</td><td>{{ food.carbos }} g</td><td>{{ formatCurrency(food.costo) }}</td>
                          <td><span :class="['badge', food.activo ? 'bg-success' : 'bg-danger']">{{ food.activo ? 'Activo' : 'Inactivo' }}</span></td>
                          <td>
                              <button class="btn btn-sm btn-outline-warning me-1" @click="showEditFoodModal(food)"><i class="fas fa-edit"></i></button>
                              <button :class="['btn', 'btn-sm', 'me-1', food.activo ? 'btn-outline-success' : 'btn-outline-danger']" @click="toggleFoodStatus(food)"><i :class="['fas', food.activo ? 'fa-toggle-on' : 'fa-toggle-off']"></i></button>
                              <button class="btn btn-sm btn-outline-danger" @click="deleteFoodPermanently(food)"><i class="fas fa-trash"></i></button>
                          </td>
                      </tr>
                      <tr v-if="filteredFoods.length === 0"><td colspan="8" class="text-center text-muted p-4">No se encontraron alimentos.</td></tr>
                  </tbody>
              </table>
          </div>
      </div>

      <div v-if="activeTab === 'menus'" class="card p-4 card-shadow">
          <div class="d-flex justify-content-between align-items-center mb-4">
              <h5 class="fw-bold">Gestión de Menús</h5>
              <button class="btn btn-success" @click="showAddMenuModal"><i class="fas fa-plus me-1"></i> Crear Menú</button>
          </div>

          <div class="mb-3">
             <div class="input-group">
                 <span class="input-group-text bg-white border-end-0"><i class="fas fa-search text-muted"></i></span>
                 <input type="text" class="form-control border-start-0" placeholder="Buscar menú..." v-model="searchMenu">
             </div>
          </div>

          <div class="table-responsive">
              <table class="table table-hover align-middle">
                  <thead class="table-light"><tr><th>ID</th><th>Imagen</th><th>Nombre</th><th>Descripción</th><th># Items</th><th>Acciones</th></tr></thead>
                  <tbody>
                      <tr v-for="menu in filteredMenus" :key="menu.id">
                          <td>#{{ menu.id }}</td>
                          <td><img :src="menu.imagen_url || 'https://via.placeholder.com/50'" @error="handleImageError" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;"></td>
                          <td><div class="fw-bold">{{ menu.nombre }}</div></td>
                          <td><small class="text-muted">{{ menu.descripcion || 'Sin descripción' }}</small></td>
                          <td><span class="badge bg-info text-dark">{{ menu.items.length }}</span></td>
                          <td>
                              <button class="btn btn-sm btn-outline-warning me-1" @click="showEditMenuModal(menu)"><i class="fas fa-edit"></i></button>
                              <button class="btn btn-sm btn-outline-primary me-1" @click="showEditMenuItems(menu)"><i class="fas fa-layer-group"></i></button>
                              <button class="btn btn-sm btn-outline-danger" @click="deleteMenu(menu)"><i class="fas fa-trash"></i></button>
                          </td>
                      </tr>
                      <tr v-if="filteredMenus.length === 0"><td colspan="6" class="text-center text-muted p-4">No se encontraron menús.</td></tr>
                  </tbody>
              </table>
          </div>
      </div>

      <div v-if="activeTab === 'orders'" class="card p-4 card-shadow">
          <div class="d-flex justify-content-between align-items-center mb-4">
              <h5 class="fw-bold">Control de Pedidos</h5>
              <div class="d-flex gap-2 align-items-center">
                  <button class="btn btn-primary-nb" @click="loadOrders"><i class="fas fa-sync-alt"></i></button>
              </div>
          </div>

          <div class="row g-2 mb-3 align-items-end">
               <div class="col-md-4">
                   <label class="form-label small text-muted fw-bold">Estado (API)</label>
                   <select class="form-select" v-model="orderFilter" @change="loadOrders">
                      <option value="Confirmada">Solo Confirmadas</option>
                      <option value="Todas">Todas</option>
                   </select>
               </div>
               <div class="col-md-4">
                    <label class="form-label small text-muted fw-bold">Buscar Usuario</label>
                    <input type="text" class="form-control" placeholder="Nombre del padre..." v-model="searchOrderUser">
               </div>
               <div class="col-md-4">
                    <label class="form-label small text-muted fw-bold">Filtrar Fecha</label>
                    <input type="date" class="form-control" v-model="filterOrderDate">
               </div>
          </div>

          <div class="table-responsive">
              <table class="table table-hover align-middle">
                  <thead class="table-light"><tr><th>Fecha Entrega</th><th>Cliente (Padre)</th><th>Para (Hijo)</th><th>Dirección</th><th>Estado</th><th>Resumen</th><th>Total</th><th>Acción</th></tr></thead>
                  <tbody>
                      <tr v-for="order in filteredOrders" :key="order.id">
                          <td>{{ formatDate(order.fecha) }}</td>
                          <td><div class="fw-bold">{{ order.padre_nombre }}</div><small class="text-muted">{{ order.padre_email }}</small></td>
                          <td><span class="badge bg-light text-dark border">{{ order.hijo_nombre }}</span></td>
                          <td><small class="text-muted">{{ order.direccion_entrega }}</small></td>
                          <td><span :class="['badge', order.estado === 'Confirmada' ? 'bg-success' : 'bg-warning text-dark']">{{ order.estado }}</span></td>
                          <td>{{ order.total_items }} items</td>
                          <td class="fw-bold text-success">{{ formatCurrency(order.costo_total) }}</td>
                          <td><button class="btn btn-sm btn-outline-info" @click="showOrderDetail(order)"><i class="fas fa-receipt"></i></button></td>
                      </tr>
                      <tr v-if="filteredOrders.length === 0"><td colspan="8" class="text-center text-muted p-4">No se encontraron pedidos con estos filtros.</td></tr>
                  </tbody>
              </table>
          </div>
      </div>
  </main>
</template>

<style scoped>
.table td, .table th { vertical-align: middle; }
:deep(.swal2-html-container) .form-label { text-align: left !important; width: 100% !important; margin-bottom: .25rem; }
</style>
