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
const searchUser = ref('');
const filterRole = ref('');
const searchFood = ref('');
const filterFoodCategory = ref('');
const searchMenu = ref('');
const orderFilter = ref('Confirmada');
const searchOrderUser = ref('');
const filterOrderDate = ref('');

const isUserAdmin = computed(() => isAdmin());
const currentUser = getUserDetail(); 

const CATEGORIAS = ["Granos", "Verduras", "Frutas", "Lácteos", "Proteínas", "Grasas", "Otros"];

// --- COMPUTED: SECCIONES DINÁMICAS (ADMIN) ---
const existingSections = computed(() => {
    const sections = new Set(['Recomendados', 'Premium']);
    predeterminedMenus.value.forEach(m => { if (m.seccion) sections.add(m.seccion); });
    return Array.from(sections).sort();
});

// --- NUEVO: AGRUPAR MENÚS POR SECCIÓN (PARA LA VISTA ADMIN) ---
const menusGroupedBySection = computed(() => {
    const groups = {};
    // Usamos filteredMenus para que la búsqueda siga funcionando
    filteredMenus.value.forEach(menu => {
        const section = menu.seccion || 'Sin Sección';
        if (!groups[section]) groups[section] = [];
        groups[section].push(menu);
    });
    
    // Ordenamos alfabéticamente las secciones (opcional)
    return Object.keys(groups).sort().reduce((obj, key) => {
        obj[key] = groups[key];
        return obj;
    }, {});
});

// --- COMPUTED PROPERTIES ---
const filteredUsers = computed(() => {
    return users.value.filter(user => {
        const matchesSearch = (user.nombre.toLowerCase().includes(searchUser.value.toLowerCase()) || user.email.toLowerCase().includes(searchUser.value.toLowerCase()));
        const matchesRole = filterRole.value ? (filterRole.value === 'Admin' ? (user.rol?.nombre === 'Admin' || user.rol_id === 2) : filterRole.value === 'Usuario' ? (user.rol?.nombre !== 'Admin' && user.rol_id !== 2) : true) : true;
        return matchesSearch && matchesRole;
    });
});

const filteredFoods = computed(() => {
    return foods.value.filter(f => {
        const matchesSearch = !searchFood.value || f.nombre.toLowerCase().includes(searchFood.value.toLowerCase());
        const matchesCat = !filterFoodCategory.value || f.categoria === filterFoodCategory.value;
        return matchesSearch && matchesCat;
    });
});

const filteredMenus = computed(() => {
    if (!searchMenu.value) return predeterminedMenus.value;
    return predeterminedMenus.value.filter(m => 
        m.nombre.toLowerCase().includes(searchMenu.value.toLowerCase()) ||
        (m.seccion && m.seccion.toLowerCase().includes(searchMenu.value.toLowerCase()))
    );
});

const filteredOrders = computed(() => {
    return orders.value.filter(o => {
        const matchesName = o.padre_nombre.toLowerCase().includes(searchOrderUser.value.toLowerCase());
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

function getCategoryBadgeClass(cat) {
    const classes = { 'Granos': 'bg-warning-subtle text-warning-emphasis', 'Verduras': 'bg-success-subtle text-success', 'Frutas': 'bg-danger-subtle text-danger', 'Lácteos': 'bg-info-subtle text-info', 'Proteínas': 'bg-primary-subtle text-primary', 'Grasas': 'bg-secondary-subtle text-secondary', 'Otros': 'bg-light text-dark border' };
    return classes[cat] || 'bg-light text-dark border';
}

// --- LOGICA DE CARGA ---
async function loadMemberships() { try { memberships.value = await apiService.get('/users/membresias/list'); } catch (e) {} }
async function loadUsers() { isLoadingUsers.value = true; try { users.value = await apiService.get('/users'); isLoadingUsers.value = false; } catch (e) { isLoadingUsers.value = false; } }
async function loadFoods() { isLoadingFoods.value = true; try { foods.value = await apiService.get('/foods?only_active=all'); isLoadingFoods.value = false; } catch (e) { isLoadingFoods.value = false; } }
async function loadPredeterminedMenus() { isLoadingMenus.value = true; try { predeterminedMenus.value = await apiService.getMenus(); isLoadingMenus.value = false; } catch (e) { isLoadingMenus.value = false; } }
async function loadOrders() { isLoadingOrders.value = true; try { const status = orderFilter.value === 'Todas' ? null : orderFilter.value; orders.value = await apiService.getAdminLunchboxes(status); isLoadingOrders.value = false; } catch (error) { isLoadingOrders.value = false; } }

// --- ACCIONES ---
async function updateUserPlan(user, newMembresiaId) { if (user.membresia_id === newMembresiaId) return; if ((await Swal.fire({ title: '¿Actualizar Plan?', icon: 'question', showCancelButton: true, confirmButtonText: 'Sí' })).isConfirmed) { await apiService.patch('/users/' + user.id, { membresia_id: newMembresiaId }); loadUsers(); } else { loadUsers(); } }
async function toggleUserStatus(user) { if (user.id === currentUser.id) return Swal.fire('Error', 'No puedes desactivarte a ti mismo', 'error'); await apiService.updateUser(user.id, { activo: !user.activo }); loadUsers(); }
async function changeUserRole(user) { if (user.id === currentUser.id) return Swal.fire('Error', 'No puedes cambiar tu propio rol', 'error'); const newRole = (user.rol_id === 2 || user.rol?.nombre === 'Admin') ? 1 : 2; if ((await Swal.fire({ title: '¿Cambiar Rol?', icon: 'warning', showCancelButton: true, confirmButtonText: 'Sí' })).isConfirmed) { await apiService.patch('/users/' + user.id, { rol_id: newRole }); loadUsers(); } }
async function deleteUserPermanently(user) { if (user.id === currentUser.id) return; if ((await Swal.fire({ title: '¿Borrar Definitivamente?', icon: 'error', showCancelButton: true, confirmButtonColor: '#d33', confirmButtonText: 'Borrar' })).isConfirmed) { await apiService.deleteUserHard(user.id); loadUsers(); } }

const showAddFoodModal = async () => {
    const catOptions = CATEGORIAS.map(c => `<option value="${c}">${c}</option>`).join('');
    const { value } = await Swal.fire({
        title: "Nuevo Alimento",
        html: `<input id="swal-nombre" class="form-control mb-2" placeholder="Nombre"><select id="swal-cat" class="form-select mb-2"><option value="">Selecciona Categoría</option>${catOptions}</select><div class="row g-2"><div class="col-4"><input id="swal-kcal" type="number" class="form-control mb-2" placeholder="Kcal"></div><div class="col-4"><input id="swal-prot" type="number" class="form-control mb-2" placeholder="Prot (g)"></div><div class="col-4"><input id="swal-carb" type="number" class="form-control mb-2" placeholder="Carb (g)"></div></div><input id="swal-costo" type="number" class="form-control mb-2" placeholder="Costo ($)"><input id="swal-img" class="form-control" placeholder="URL Imagen (Opcional)">`,
        showCancelButton: true, confirmButtonText: 'Guardar',
        preConfirm: () => { return { nombre: document.getElementById('swal-nombre').value, categoria: document.getElementById('swal-cat').value, kcal: parseFloat(document.getElementById('swal-kcal').value), proteinas: parseFloat(document.getElementById('swal-prot').value), carbos: parseFloat(document.getElementById('swal-carb').value), costo: parseFloat(document.getElementById('swal-costo').value), imagen_url: document.getElementById('swal-img').value || null, activo: true } }
    });
    if (value) { if(!value.categoria) return Swal.fire('Error', 'Categoría requerida', 'error'); try { await apiService.post('/foods', value); Swal.fire('Éxito', 'Alimento creado', 'success'); loadFoods(); } catch(e) { Swal.fire('Error', e.message, 'error'); } }
}

const showEditFoodModal = async (f) => {
    const catOptions = CATEGORIAS.map(c => `<option value="${c}" ${c === f.categoria ? 'selected' : ''}>${c}</option>`).join('');
    const { value } = await Swal.fire({
        title: "Editar Alimento",
        html: `<label class="text-start w-100 small fw-bold">Nombre</label><input id="swal-nombre" class="form-control mb-2" value="${f.nombre}"><label class="text-start w-100 small fw-bold">Categoría</label><select id="swal-cat" class="form-select mb-2">${catOptions}</select><div class="row g-2"><div class="col-4"><label class="small">Kcal</label><input id="swal-kcal" type="number" class="form-control" value="${f.kcal}"></div><div class="col-4"><label class="small">Prot</label><input id="swal-prot" type="number" class="form-control" value="${f.proteinas}"></div><div class="col-4"><label class="small">Carb</label><input id="swal-carb" type="number" class="form-control" value="${f.carbos}"></div></div><label class="text-start w-100 small fw-bold mt-2">Costo</label><input id="swal-costo" type="number" class="form-control mb-2" value="${f.costo}"><label class="text-start w-100 small fw-bold">Imagen</label><input id="swal-img" class="form-control" value="${f.imagen_url || ''}">`,
        showCancelButton: true, confirmButtonText: 'Actualizar',
        preConfirm: () => { return { nombre: document.getElementById('swal-nombre').value, categoria: document.getElementById('swal-cat').value, kcal: parseFloat(document.getElementById('swal-kcal').value), proteinas: parseFloat(document.getElementById('swal-prot').value), carbos: parseFloat(document.getElementById('swal-carb').value), costo: parseFloat(document.getElementById('swal-costo').value), imagen_url: document.getElementById('swal-img').value || null } }
    });
    if (value) { await apiService.patch('/foods/' + f.id, value); loadFoods(); }
}

const toggleFoodStatus = async (f) => { await apiService.patch('/foods/' + f.id, { activo: !f.activo }); loadFoods(); }
const deleteFoodPermanently = async (f) => { if ((await Swal.fire({ title: '¿Borrar?', text: 'Se eliminará de la BD', icon: 'error', showCancelButton: true, confirmButtonColor: '#d33' })).isConfirmed) { await apiService.deleteFoodHard(f.id); loadFoods(); } }

// --- MENÚS ---
const showAddMenuModal = async () => {
    const sectionOptions = existingSections.value.map(s => `<option value="${s}">`).join('');
    const { value } = await Swal.fire({
        title: "Crear Menú",
        html: `
            <input id="menu-nombre" class="form-control mb-2" placeholder="Nombre del Menú">
            <label class="w-100 text-start small fw-bold text-muted">Sección</label>
            <input id="menu-seccion" class="form-control mb-2" placeholder="Ej: Sopas..." list="secciones-list">
            <datalist id="secciones-list">${sectionOptions}</datalist>
            <input id="menu-etiqueta" class="form-control mb-2" placeholder="Etiqueta (Ej: Nuevo 🔥)">
            <textarea id="menu-desc" class="form-control mb-2" placeholder="Descripción"></textarea>
            <input id="menu-img" class="form-control" placeholder="URL Imagen">
        `,
        showCancelButton: true, confirmButtonText: 'Crear',
        preConfirm: () => {
            const nombre = document.getElementById('menu-nombre').value;
            if (!nombre) Swal.showValidationMessage('Nombre requerido');
            return { nombre: nombre, seccion: document.getElementById('menu-seccion').value || "Recomendados", etiqueta: document.getElementById('menu-etiqueta').value || null, descripcion: document.getElementById('menu-desc').value, imagen_url: document.getElementById('menu-img').value }
        }
    });
    if (value) { try { await apiService.createMenu(value); Swal.fire('Creado', 'Menú creado', 'success'); loadPredeterminedMenus(); } catch (error) { Swal.fire('Error', error.message, 'error'); } }
};

const showEditMenuModal = async (menu) => {
    const sectionOptions = existingSections.value.map(s => `<option value="${s}">`).join('');
    const { value } = await Swal.fire({
        title: "Editar Menú",
        html: `
            <label class="w-100 text-start fw-bold small">Nombre</label><input id="edit-menu-nombre" class="form-control mb-2" value="${menu.nombre}">
            <label class="w-100 text-start fw-bold small">Sección</label><input id="edit-menu-seccion" class="form-control mb-2" value="${menu.seccion || 'Recomendados'}" list="secciones-list-edit"><datalist id="secciones-list-edit">${sectionOptions}</datalist>
            <label class="w-100 text-start fw-bold small">Etiqueta Visual</label><input id="edit-menu-etiqueta" class="form-control mb-2" value="${menu.etiqueta || ''}">
            <label class="w-100 text-start fw-bold small">Descripción</label><textarea id="edit-menu-desc" class="form-control mb-2">${menu.descripcion || ''}</textarea>
            <label class="w-100 text-start fw-bold small">URL Imagen</label><input id="edit-menu-img" class="form-control" value="${menu.imagen_url || ''}">
        `,
        showCancelButton: true, confirmButtonText: 'Guardar',
        preConfirm: () => { return { nombre: document.getElementById('edit-menu-nombre').value, seccion: document.getElementById('edit-menu-seccion').value, etiqueta: document.getElementById('edit-menu-etiqueta').value, descripcion: document.getElementById('edit-menu-desc').value, imagen_url: document.getElementById('edit-menu-img').value } }
    });
    if (value) { try { await apiService.updateMenu(menu.id, value); Swal.fire('Actualizado', 'Menú actualizado', 'success'); loadPredeterminedMenus(); } catch (error) { Swal.fire('Error', error.message, 'error'); } }
};

const deleteMenu = async (menu) => { if ((await Swal.fire({ title: '¿Borrar?', icon: 'warning', showCancelButton: true, confirmButtonColor: '#d33' })).isConfirmed) { await apiService.deleteMenu(menu.id); loadPredeterminedMenus(); } }

const showEditMenuItems = async (menu) => {
    if (foods.value.length === 0) await loadFoods();
    const updateSwalContent = async (currentMenuId) => {
        const menuDetail = await apiService.getMenuDetail(currentMenuId);
        let itemsHtml = '<ul class="list-group mb-3">';
        if (menuDetail.items.length === 0) itemsHtml += '<li class="list-group-item text-muted text-center">Sin alimentos</li>';
        else { menuDetail.items.forEach(item => { itemsHtml += `<li class="list-group-item d-flex justify-content-between align-items-center"><span>${item.alimento?.nombre} (x${item.cantidad})</span><button class="btn btn-sm btn-outline-danger btn-delete-item" data-id="${item.alimento_id}"><i class="fas fa-trash"></i></button></li>`; }); }
        itemsHtml += '</ul>';
        const foodOptions = foods.value.filter(f => f.activo).map(f => `<option value="${f.id}">${f.nombre}</option>`).join('');
        Swal.getHtmlContainer().innerHTML = `<div class="text-start"><h6>Items:</h6>${itemsHtml}<hr><h6>Agregar:</h6><div class="d-flex gap-2"><select id="add-food-id" class="form-select"><option value="">Seleccionar...</option>${foodOptions}</select><input id="add-food-qty" type="number" class="form-control" value="1" style="width: 80px;"><button id="btn-add-item" class="btn btn-success"><i class="fas fa-plus"></i></button></div></div>`;
        document.getElementById('btn-add-item').onclick = async () => { const fid = document.getElementById('add-food-id').value; const qty = document.getElementById('add-food-qty').value; if(fid) { try { await apiService.addMenuItem(currentMenuId, { alimento_id: parseInt(fid), cantidad: parseInt(qty) }); await updateSwalContent(currentMenuId); } catch(e) { Swal.showValidationMessage(e.message); } } };
        document.querySelectorAll('.btn-delete-item').forEach(btn => { btn.onclick = async () => { try { await apiService.removeMenuItem(currentMenuId, btn.getAttribute('data-id')); await updateSwalContent(currentMenuId); } catch(e){ Swal.showValidationMessage(e.message); } } });
    };
    await Swal.fire({ title: `Ingredientes: ${menu.nombre}`, html: 'Cargando...', showConfirmButton: false, showCloseButton: true, width: 600, didOpen: () => updateSwalContent(menu.id), willClose: () => loadPredeterminedMenus() });
};

const showOrderDetail = (order) => {
    const itemsHtml = order.items_detalle.map(i => `<li>${i}</li>`).join('');
    Swal.fire({ title: `Pedido #${order.id}`, html: `<div class="text-start"><p><strong>Cliente:</strong> ${order.padre_nombre}</p><p><strong>Hijo:</strong> ${order.hijo_nombre}</p><p class="alert alert-info p-1"><small><i class="fas fa-map-marker-alt"></i> <strong>Dirección:</strong> ${order.direccion_entrega}</small></p><hr><ul>${itemsHtml}</ul><p class="text-end"><strong>Total: ${formatCurrency(order.costo_total)}</strong></p></div>` });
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
  <main class="flex-grow-1 p-4 bg-light-subtle">
    <div class="d-flex justify-content-between align-items-center mb-5">
        <div><h1 class="h3 fw-bold mb-1 text-gradient-danger">Centro de Comando</h1><p class="text-muted mb-0">Gestión integral de la plataforma NutriBox.</p></div>
    </div>

    <div class="d-flex justify-content-center mb-4">
        <nav class="nav nav-pills bg-white p-2 rounded-pill shadow-sm">
            <a class="nav-link rounded-pill px-4 fw-bold transition-all" :class="{ 'active-tab': activeTab === 'users' }" href="#" @click.prevent="activeTab = 'users'"><i class="fas fa-users me-2"></i>Usuarios</a>
            <a class="nav-link rounded-pill px-4 fw-bold transition-all" :class="{ 'active-tab': activeTab === 'foods' }" href="#" @click.prevent="activeTab = 'foods'"><i class="fas fa-utensils me-2"></i>Alimentos</a>
            <a class="nav-link rounded-pill px-4 fw-bold transition-all" :class="{ 'active-tab': activeTab === 'menus' }" href="#" @click.prevent="activeTab = 'menus'"><i class="fas fa-book-open me-2"></i>Menús</a>
            <a class="nav-link rounded-pill px-4 fw-bold transition-all" :class="{ 'active-tab': activeTab === 'orders' }" href="#" @click.prevent="activeTab = 'orders'"><i class="fas fa-receipt me-2"></i>Pedidos</a>
        </nav>
    </div>

    <div class="card border-0 shadow-sm rounded-4 overflow-hidden bg-white min-vh-50">
        <div class="card-body p-4">
            
            <div v-if="activeTab === 'users'" class="fade-in">
                <div class="d-flex flex-column flex-md-row justify-content-between align-items-center mb-4 gap-3">
                    <h5 class="fw-bold text-dark m-0">Base de Usuarios</h5>
                    <div class="d-flex gap-2 w-100 w-md-auto">
                         <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light flex-grow-1">
                            <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-search"></i></span>
                            <input v-model="searchUser" type="text" class="form-control bg-light border-0" placeholder="Buscar usuario...">
                        </div>
                        <select v-model="filterRole" class="form-select border-0 bg-light shadow-sm rounded-pill w-auto cursor-pointer">
                            <option value="">Todos</option>
                            <option value="Admin">Admins</option>
                            <option value="Usuario">Usuarios</option>
                        </select>
                         <button class="btn btn-light rounded-circle shadow-sm" @click="loadUsers" title="Refrescar"><i class="fas fa-sync-alt text-primary"></i></button>
                    </div>
                </div>
                <div class="table-responsive">
                    <table class="table align-middle table-hover mb-0">
                        <thead class="bg-light">
                            <tr>
                                <th class="text-secondary small text-uppercase border-0 ps-4 rounded-start">Usuario</th>
                                <th class="text-secondary small text-uppercase border-0">Rol</th>
                                <th class="text-secondary small text-uppercase border-0">Estado</th>
                                <th class="text-secondary small text-uppercase border-0">Membresía</th>
                                <th class="text-secondary small text-uppercase border-0 pe-4 rounded-end text-end">Acciones</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="user in filteredUsers" :key="user.id">
                                <td class="ps-4"><div class="d-flex align-items-center"><div class="avatar-circle-sm bg-gradient-primary text-white me-3">{{ user.nombre.charAt(0).toUpperCase() }}</div><div><div class="fw-bold text-dark">{{ user.nombre }}</div><div class="small text-muted">{{ user.email }}</div></div></div></td>
                                <td><span :class="['badge', 'rounded-pill', 'px-3', (user.rol?.nombre === 'Admin' || user.rol_id === 2) ? 'bg-danger-subtle text-danger' : 'bg-info-subtle text-info']">{{ user.rol?.nombre || 'Usuario' }}</span></td>
                                <td><span :class="['badge', 'rounded-pill', 'px-3', user.activo ? 'bg-success-subtle text-success' : 'bg-secondary-subtle text-secondary']">{{ user.activo ? 'Activo' : 'Inactivo' }}</span></td>
                                <td><select class="form-select form-select-sm border-0 bg-light rounded-pill cursor-pointer" :value="user.membresia_id" @change="updateUserPlan(user, parseInt($event.target.value))" style="width: 120px;"><option v-for="m in memberships" :key="m.id" :value="m.id">{{ m.tipo }}</option></select></td>
                                <td class="text-end pe-4"><div class="d-flex justify-content-end gap-1"><button @click="changeUserRole(user)" class="btn btn-icon btn-light text-dark" title="Cambiar Rol"><i class="fas fa-user-shield"></i></button><button @click="toggleUserStatus(user)" class="btn btn-icon btn-light" :class="user.activo ? 'text-warning' : 'text-success'" title="Estado"><i :class="user.activo ? 'fas fa-ban' : 'fas fa-check'"></i></button><button @click="deleteUserPermanently(user)" class="btn btn-icon btn-light text-danger" title="Eliminar"><i class="fas fa-trash"></i></button></div></td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div v-if="activeTab === 'foods'" class="fade-in">
                <div class="d-flex flex-column flex-md-row justify-content-between align-items-center mb-4 gap-3">
                     <h5 class="fw-bold text-dark m-0">Catálogo</h5>
                     <div class="d-flex gap-2 w-100 w-md-auto">
                         <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light flex-grow-1">
                             <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-search"></i></span>
                             <input v-model="searchFood" type="text" class="form-control bg-light border-0" placeholder="Buscar alimento...">
                         </div>
                         <select v-model="filterFoodCategory" class="form-select border-0 bg-light shadow-sm rounded-pill w-auto cursor-pointer">
                             <option value="">Todas</option>
                             <option v-for="cat in CATEGORIAS" :key="cat" :value="cat">{{ cat }}</option>
                         </select>
                         <button class="btn btn-primary-nb rounded-pill px-4 fw-bold shadow-sm" @click="showAddFoodModal"><i class="fas fa-plus me-2"></i>Nuevo</button>
                     </div>
                </div>
                <div class="table-responsive">
                     <table class="table align-middle table-hover mb-0">
                        <thead class="bg-light"><tr><th class="text-secondary small text-uppercase border-0 ps-4 rounded-start">Producto</th><th class="text-secondary small text-uppercase border-0">Categoría</th><th class="text-secondary small text-uppercase border-0">Info</th><th class="text-secondary small text-uppercase border-0">Costo</th><th class="text-secondary small text-uppercase border-0">Estado</th><th class="text-secondary small text-uppercase border-0 pe-4 rounded-end text-end">Acciones</th></tr></thead>
                        <tbody>
                            <tr v-for="food in filteredFoods" :key="food.id">
                                <td class="ps-4"><div class="d-flex align-items-center"><img :src="food.imagen_url || 'https://via.placeholder.com/50'" @error="handleImageError" class="rounded-3 shadow-sm me-3 object-fit-cover" style="width: 48px; height: 48px;"><span class="fw-bold text-dark">{{ food.nombre }}</span></div></td>
                                <td><span :class="['badge', 'rounded-pill', 'px-3', getCategoryBadgeClass(food.categoria)]">{{ food.categoria }}</span></td>
                                <td><small class="text-muted fw-medium">{{ food.kcal }} kcal</small></td>
                                <td class="fw-bold text-success">{{ formatCurrency(food.costo) }}</td>
                                <td><span :class="['badge', 'rounded-pill', 'px-3', food.activo ? 'bg-success-subtle text-success' : 'bg-danger-subtle text-danger']">{{ food.activo ? 'Activo' : 'Inactivo' }}</span></td>
                                <td class="text-end pe-4"><div class="d-flex justify-content-end gap-1"><button class="btn btn-icon btn-light text-primary" @click="showEditFoodModal(food)"><i class="fas fa-pen"></i></button><button class="btn btn-icon btn-light" :class="food.activo ? 'text-warning' : 'text-success'" @click="toggleFoodStatus(food)"><i :class="food.activo ? 'fas fa-eye-slash' : 'fas fa-eye'"></i></button><button class="btn btn-icon btn-light text-danger" @click="deleteFoodPermanently(food)"><i class="fas fa-trash"></i></button></div></td>
                            </tr>
                        </tbody>
                     </table>
                </div>
            </div>

            <div v-if="activeTab === 'menus'" class="fade-in">
                 <div class="d-flex flex-column flex-md-row justify-content-between align-items-center mb-4 gap-3">
                     <h5 class="fw-bold text-dark m-0">Gestión de Menús</h5>
                     <div class="d-flex gap-2 w-100 w-md-auto">
                        <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light flex-grow-1">
                            <span class="input-group-text bg-light border-0 ps-3 text-muted"><i class="fas fa-search"></i></span>
                            <input v-model="searchMenu" type="text" class="form-control bg-light border-0" placeholder="Buscar menú...">
                        </div>
                        <button class="btn btn-primary-nb rounded-pill px-4 fw-bold shadow-sm" @click="showAddMenuModal"><i class="fas fa-plus me-2"></i>Crear Menú</button>
                     </div>
                 </div>
                 
                 <div v-for="(menus, sectionName) in menusGroupedBySection" :key="sectionName" class="mb-5">
                     
                     <h6 class="fw-bold text-primary-nb text-uppercase small ls-1 mb-3 border-bottom pb-2">
                        <i class="fas fa-folder-open me-2"></i>{{ sectionName }}
                     </h6>

                     <div class="row g-4">
                         <div class="col-md-6 col-xl-4" v-for="menu in menus" :key="menu.id">
                             <div class="card h-100 border-0 shadow-sm rounded-4 overflow-hidden menu-card-admin">
                                 <div class="position-relative" style="height: 140px;">
                                     <img :src="menu.imagen_url || 'https://via.placeholder.com/300'" @error="handleImageError" class="w-100 h-100 object-fit-cover">
                                     <div class="position-absolute top-0 end-0 m-2">
                                         <span class="badge bg-white text-dark shadow-sm rounded-pill">{{ menu.items.length }} items</span>
                                     </div>
                                     <div class="position-absolute bottom-0 start-0 m-2" v-if="menu.etiqueta">
                                         <span class="badge bg-warning text-dark shadow-sm">{{ menu.etiqueta }}</span>
                                     </div>
                                 </div>
                                 
                                 <div class="card-body p-3 d-flex flex-column">
                                     <h6 class="fw-bold text-dark mb-1">{{ menu.nombre }}</h6>
                                     <p class="text-muted small text-truncate mb-2">{{ menu.descripcion || 'Sin descripción' }}</p>
                                     
                                     <div class="mt-2 mb-3 bg-light rounded-3 p-2 border">
                                         <small class="d-block text-muted text-uppercase fw-bold mb-1" style="font-size: 0.65rem;">Contenido:</small>
                                         <ul class="list-unstyled mb-0 small text-secondary" style="font-size: 0.75rem;">
                                             <li v-for="item in menu.items.slice(0, 3)" :key="item.id" class="text-truncate">
                                                 <i class="fas fa-check text-success me-1"></i> {{ item.alimento?.nombre }}
                                             </li>
                                             <li v-if="menu.items.length > 3" class="text-muted fst-italic ps-3">
                                                 + {{ menu.items.length - 3 }} más...
                                             </li>
                                             <li v-if="menu.items.length === 0" class="text-muted ps-3">Sin ingredientes</li>
                                         </ul>
                                     </div>

                                     <div class="d-flex justify-content-end gap-2 mt-auto">
                                         <button class="btn btn-sm btn-light rounded-pill px-3 border" @click="showEditMenuItems(menu)"><i class="fas fa-list-ul me-1"></i> Items</button>
                                         <button class="btn btn-sm btn-light text-primary rounded-circle border" @click="showEditMenuModal(menu)"><i class="fas fa-pen"></i></button>
                                         <button class="btn btn-sm btn-light text-danger rounded-circle border" @click="deleteMenu(menu)"><i class="fas fa-trash"></i></button>
                                     </div>
                                 </div>
                             </div>
                         </div>
                     </div>
                 </div>
                 
                 <div v-if="Object.keys(menusGroupedBySection).length === 0" class="text-center py-5 text-muted">
                     No hay menús creados aún.
                 </div>
            </div>

            <div v-if="activeTab === 'orders'" class="fade-in">
                <div class="d-flex flex-column flex-md-row justify-content-between align-items-center mb-4 gap-3">
                    <h5 class="fw-bold text-dark m-0">Historial de Pedidos</h5>
                    <div class="d-flex gap-2 w-100 w-md-auto">
                        <select v-model="orderFilter" @change="loadOrders" class="form-select border-0 bg-light shadow-sm rounded-pill w-auto cursor-pointer">
                            <option value="Confirmada">Confirmadas</option>
                            <option value="Todas">Todas</option>
                        </select>
                        <input type="date" class="form-control bg-light border-0 rounded-pill shadow-sm w-auto" v-model="filterOrderDate">
                        <button class="btn btn-light rounded-circle shadow-sm" @click="loadOrders"><i class="fas fa-sync-alt text-primary"></i></button>
                    </div>
                 </div>
                 <div class="table-responsive">
                    <table class="table align-middle table-hover mb-0">
                        <thead class="bg-light">
                            <tr><th class="text-secondary small text-uppercase border-0 ps-4 rounded-start">Fecha</th><th class="text-secondary small text-uppercase border-0">Cliente</th><th class="text-secondary small text-uppercase border-0">Hijo</th><th class="text-secondary small text-uppercase border-0">Total</th><th class="text-secondary small text-uppercase border-0">Estado</th><th class="text-secondary small text-uppercase border-0 pe-4 rounded-end text-end">Detalle</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="order in filteredOrders" :key="order.id">
                                <td class="ps-4 text-muted fw-medium">{{ formatDate(order.fecha) }}</td>
                                <td><div class="fw-bold text-dark">{{ order.padre_nombre }}</div><small class="text-muted">{{ order.padre_email }}</small></td>
                                <td><span class="badge bg-light text-dark border rounded-pill px-3">{{ order.hijo_nombre }}</span></td>
                                <td class="fw-bold text-success">{{ formatCurrency(order.costo_total) }}</td>
                                <td><span :class="['badge', 'rounded-pill', 'px-3', order.estado === 'Confirmada' ? 'bg-success-subtle text-success' : 'bg-warning-subtle text-warning-emphasis']">{{ order.estado }}</span></td>
                                <td class="text-end pe-4"><button class="btn btn-icon btn-light text-info" @click="showOrderDetail(order)"><i class="fas fa-eye"></i></button></td>
                            </tr>
                        </tbody>
                    </table>
                 </div>
            </div>

        </div>
    </div>
  </main>
</template>

<style scoped>
.bg-light-subtle { background-color: #f8f9fa !important; }
.bg-success-subtle { background-color: #e8f5e9 !important; }
.bg-danger-subtle { background-color: #ffebee !important; }
.bg-info-subtle { background-color: #e3f2fd !important; }
.bg-warning-subtle { background-color: #fff8e1 !important; }
.bg-secondary-subtle { background-color: #eceff1 !important; }
.bg-primary-subtle { background-color: #e8eaf6 !important; }

.text-gradient-danger {
    background: linear-gradient(90deg, #d32f2f, #ff5252);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.bg-primary-nb { background-color: #4CAF50 !important; border: none; color: white; }
.btn-primary-nb:hover { background-color: #388E3C !important; }

.nav-pills .nav-link { color: #6c757d; transition: all 0.3s; }
.nav-pills .active-tab { background-color: #212529 !important; color: #fff !important; box-shadow: 0 4px 10px rgba(0,0,0,0.2); }

.btn-icon { width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; border-radius: 50%; transition: all 0.2s; }
.btn-icon:hover { transform: scale(1.1); background-color: #e9ecef; }

.avatar-circle-sm { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; background: linear-gradient(135deg, #667eea, #764ba2); }
.menu-card-admin { transition: transform 0.2s; }
.menu-card-admin:hover { transform: translateY(-3px); box-shadow: 0 10px 20px rgba(0,0,0,0.08) !important; }
.object-fit-cover { object-fit: cover; }
.cursor-pointer { cursor: pointer; }
.fade-in { animation: fadeIn 0.4s ease-in-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

.ls-1 { letter-spacing: 1px; }
</style>
