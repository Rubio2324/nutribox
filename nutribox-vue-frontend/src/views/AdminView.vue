<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { isAdmin, getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';

// Estado
const activeTab = ref('users'); 
const users = ref([]);
const memberships = ref([]);
const foods = ref([]);
const predeterminedMenus = ref([]);

const isLoadingUsers = ref(false);
const isLoadingFoods = ref(false);
const isLoadingMenus = ref(false);

const isUserAdmin = computed(() => isAdmin());
const currentUser = getUserDetail(); 

function formatCurrency(value) {
    const numberValue = Number(value);
    if (isNaN(numberValue)) return '$ 0';
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0, maximumFractionDigits: 0 }).format(numberValue);
}

// --- Lógica de Usuarios ---

async function loadMemberships() {
    try {
        memberships.value = await apiService.get('/users/membresias/list');
    } catch (error) {
        console.error("Error cargando membresías", error);
    }
}

async function loadUsers() {
    isLoadingUsers.value = true;
    try {
        users.value = await apiService.get('/users');
        isLoadingUsers.value = false;
    } catch (error) {
        isLoadingUsers.value = false;
        Swal.fire('Error', 'No se pudieron cargar los usuarios', 'error');
    }
}

async function updateUserPlan(user, newMembresiaId) {
    if (user.membresia_id === newMembresiaId) return;
    const planName = memberships.value.find(m => m.id === newMembresiaId)?.tipo;
    const result = await Swal.fire({
        title: '¿Cambiar Membresía?',
        text: `Vas a cambiar el plan de ${user.nombre} a "${planName}".`,
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#4CAF50',
        confirmButtonText: 'Sí, actualizar'
    });
    if (result.isConfirmed) {
        try {
            Swal.showLoading();
            await apiService.patch('/users/' + user.id, { membresia_id: newMembresiaId });
            Swal.close();
            Swal.fire('Actualizado', `El usuario ahora es ${planName}`, 'success');
            await loadUsers(); 
        } catch (error) {
            Swal.close();
            Swal.fire('Error', error.message || 'No se pudo actualizar el usuario', 'error');
            loadUsers(); 
        }
    } else {
        loadUsers(); 
    }
}

async function toggleUserStatus(user) {
    if (user.id === currentUser.id) {
        Swal.fire('Acción Bloqueada', 'No puedes desactivar tu propia cuenta.', 'warning');
        return;
    }
    const newStatus = !user.activo;
    try {
        Swal.showLoading();
        await apiService.updateUser(user.id, { activo: newStatus });
        Swal.close();
        const toast = Swal.mixin({ toast: true, position: 'top-end', showConfirmButton: false, timer: 3000, timerProgressBar: true });
        toast.fire({ icon: 'success', title: `Usuario ${newStatus ? 'activado' : 'desactivado'}` });
        await loadUsers();
    } catch (error) {
        Swal.close();
        Swal.fire('Error', error.message, 'error');
    }
}

async function changeUserRole(user) {
    const isCurrentlyAdmin = (user.rol_id === 2 || user.rol?.nombre === 'Admin');
    const newRoleId = isCurrentlyAdmin ? 1 : 2;
    const actionText = isCurrentlyAdmin ? "Degradar a Usuario" : "Promover a Administrador";
    const confirmColor = isCurrentlyAdmin ? '#DC3545' : '#4CAF50'; 

    if (user.id === currentUser.id) {
        Swal.fire('Acción Bloqueada', 'No puedes quitarte el rol de Admin a ti mismo.', 'warning');
        return;
    }

    const result = await Swal.fire({
        title: `¿${actionText}?`,
        icon: 'question',
        showCancelButton: true,
        confirmButtonColor: confirmColor,
        confirmButtonText: `Sí, ${isCurrentlyAdmin ? 'degradar' : 'promover'}`
    });

    if (result.isConfirmed) {
        try {
            Swal.showLoading();
            await apiService.patch('/users/' + user.id, { rol_id: newRoleId });
            Swal.close();
            Swal.fire('Rol Actualizado', `Usuario actualizado.`, 'success');
            await loadUsers();
        } catch (error) {
            Swal.close();
            Swal.fire('Error', error.message, 'error');
        }
    }
}

async function deleteUserPermanently(user) {
    if (user.id === currentUser.id) return;
    const result = await Swal.fire({
        title: '¿Eliminar Permanentemente?',
        text: `Se borrarán todos los datos de ${user.nombre}. IRREVERSIBLE.`,
        icon: 'error',
        showCancelButton: true,
        confirmButtonColor: '#d33',
        confirmButtonText: 'Sí, eliminar'
    });
    if (result.isConfirmed) {
        try {
            await apiService.deleteUserHard(user.id);
            Swal.fire('Eliminado', '', 'success');
            await loadUsers();
        } catch (error) {
            Swal.fire('Error', error.message, 'error');
        }
    }
}

// --- Lógica de Alimentos ---

async function loadFoods() {
    isLoadingFoods.value = true;
    try {
        foods.value = await apiService.get('/foods?only_active=all');
        isLoadingFoods.value = false;
    } catch (error) {
        isLoadingFoods.value = false;
    }
}

const showAddFoodModal = async () => {
    const { value: formValues } = await Swal.fire({
        title: "Agregar Nuevo Alimento",
        html: `
            <label class="form-label text-start w-100">Nombre</label><input id="swal-nombre" class="form-control" required>
            <label class="form-label text-start w-100 mt-2">Calorías</label><input id="swal-kcal" type="number" step="0.1" class="form-control" required>
            <label class="form-label text-start w-100 mt-2">Proteínas</label><input id="swal-proteinas" type="number" step="0.1" class="form-control" required>
            <label class="form-label text-start w-100 mt-2">Carbohidratos</label><input id="swal-carbos" type="number" step="0.1" class="form-control" required>
            <label class="form-label text-start w-100 mt-2">Costo</label><input id="swal-costo" type="number" step="1" class="form-control" required>
            <label class="form-label text-start w-100 mt-2">URL Imagen</label><input id="swal-imagen-url" class="form-control">
        `,
        focusConfirm: false, showCancelButton: true, confirmButtonText: "Guardar",
        preConfirm: () => {
            const n = document.getElementById("swal-nombre").value, k = document.getElementById("swal-kcal").value, p = document.getElementById("swal-proteinas").value, c = document.getElementById("swal-carbos").value, cost = document.getElementById("swal-costo").value;
            if (!n || !k || !p || !c || !cost) { Swal.showValidationMessage("Campos requeridos"); return false; }
            return { nombre: n, kcal: parseFloat(k), proteinas: parseFloat(p), carbos: parseFloat(c), costo: parseFloat(cost), imagen_url: document.getElementById("swal-imagen-url").value || null, activo: true };
        }
    });
    if (formValues) {
        await apiService.post('/foods', formValues);
        Swal.fire('Éxito', 'Alimento agregado', 'success'); await loadFoods();
    }
};

const showEditFoodModal = async (foodToEdit) => {
    const { value: formValues } = await Swal.fire({
        title: "Editar Alimento",
        html: `
            <label class="form-label text-start w-100">Nombre</label><input id="swal-nombre" class="form-control" value="${foodToEdit.nombre}" required>
            <label class="form-label text-start w-100 mt-2">Calorías</label><input id="swal-kcal" type="number" step="0.1" class="form-control" value="${foodToEdit.kcal}" required>
            <label class="form-label text-start w-100 mt-2">Proteínas</label><input id="swal-proteinas" type="number" step="0.1" class="form-control" value="${foodToEdit.proteinas}" required>
            <label class="form-label text-start w-100 mt-2">Carbohidratos</label><input id="swal-carbos" type="number" step="0.1" class="form-control" value="${foodToEdit.carbos}" required>
            <label class="form-label text-start w-100 mt-2">Costo</label><input id="swal-costo" type="number" step="1" class="form-control" value="${foodToEdit.costo}" required>
            <label class="form-label text-start w-100 mt-2">URL Imagen</label><input id="swal-imagen-url" class="form-control" value="${foodToEdit.imagen_url || ''}">
        `,
        focusConfirm: false, showCancelButton: true, confirmButtonText: "Guardar",
        preConfirm: () => {
             return { nombre: document.getElementById("swal-nombre").value, kcal: parseFloat(document.getElementById("swal-kcal").value), proteinas: parseFloat(document.getElementById("swal-proteinas").value), carbos: parseFloat(document.getElementById("swal-carbos").value), costo: parseFloat(document.getElementById("swal-costo").value), imagen_url: document.getElementById("swal-imagen-url").value || null };
        }
    });
    if (formValues) {
        await apiService.patch('/foods/' + foodToEdit.id, formValues);
        Swal.fire('Éxito', 'Actualizado', 'success'); await loadFoods();
    }
};

const toggleFoodStatus = async (food) => {
    try {
        await apiService.patch('/foods/' + food.id, { activo: !food.activo });
        const status = !food.activo ? "Activado" : "Desactivado";
        const toast = Swal.mixin({ toast: true, position: 'top-end', showConfirmButton: false, timer: 3000, timerProgressBar: true });
        toast.fire({ icon: 'success', title: `Alimento ${status}` });
        await loadFoods();
    } catch (error) {
        Swal.fire('Error', error.message, 'error');
    }
};

async function deleteFoodPermanently(food) {
    const result = await Swal.fire({
        title: '¿Eliminar Alimento?',
        text: `Se borrará "${food.nombre}" de la base de datos.`,
        icon: 'error',
        showCancelButton: true,
        confirmButtonColor: '#d33',
        confirmButtonText: 'Sí, borrar'
    });
    if (result.isConfirmed) {
        try {
            await apiService.deleteFoodHard(food.id);
            Swal.fire('Borrado', 'Alimento eliminado permanentemente.', 'success');
            await loadFoods();
        } catch (error) {
            Swal.fire('Error', error.message, 'error');
        }
    }
}

// --- Menús ---
async function loadPredeterminedMenus() { try { predeterminedMenus.value = await apiService.get('/menus-predeterminados'); } catch (e) {} }
const showAddPredeterminedMenuModal = () => Swal.fire('Info', 'Próximamente', 'info');
const showEditPredeterminedMenuItemsModal = () => Swal.fire('Info', 'Próximamente', 'info');
const deletePredeterminedMenu = () => Swal.fire('Info', 'Próximamente', 'info');

onMounted(async () => {
    if (!isUserAdmin.value) { Swal.fire('Acceso Denegado', '', 'error'); authService.logout(); return; }
    await loadMemberships(); loadUsers(); loadFoods(); loadPredeterminedMenus();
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
      </ul>

      <div v-if="activeTab === 'users'" class="card p-4 card-shadow">
          <div class="d-flex justify-content-between align-items-center mb-4">
              <h5 class="fw-bold">Cuentas Registradas</h5>
              <button class="btn btn-sm btn-outline-primary" @click="loadUsers"><i class="fas fa-sync-alt"></i> Refrescar</button>
          </div>
          <div v-if="isLoadingUsers" class="text-center p-5"><i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i></div>
          <div v-else class="table-responsive">
              <table class="table table-hover align-middle">
                  <thead class="table-light">
                      <tr><th>ID</th><th>Nombre</th><th>Email</th><th>Rol</th><th>Estado</th><th>Membresía</th><th>Acciones</th></tr>
                  </thead>
                  <tbody>
                      <tr v-for="user in users" :key="user.id">
                          <td>#{{ user.id }}</td>
                          <td><div class="fw-bold">{{ user.nombre }}</div></td>
                          <td>{{ user.email }}</td>
                          <td>
                              <span :class="['badge', (user.rol?.nombre === 'Admin' || user.rol_id === 2) ? 'bg-danger' : 'bg-secondary']">
                                  {{ user.rol?.nombre || (user.rol_id === 2 ? 'Admin' : 'Usuario') }}
                              </span>
                          </td>
                          <td><span :class="['badge', user.activo ? 'bg-success' : 'bg-secondary']">{{ user.activo ? 'Activo' : 'Inactivo' }}</span></td>
                          <td>
                            <select class="form-select form-select-sm" style="min-width: 120px;" :value="user.membresia_id" @change="updateUserPlan(user, parseInt($event.target.value))">
                                <option v-for="m in memberships" :key="m.id" :value="m.id">{{ m.tipo }}</option>
                            </select>
                          </td>
                          <td>
                              <button :class="['btn', 'btn-sm', 'me-1', (user.rol_id === 2 || user.rol?.nombre === 'Admin') ? 'btn-outline-danger' : 'btn-outline-primary']" @click="changeUserRole(user)" :title="(user.rol_id === 2) ? 'Degradar' : 'Promover'"><i :class="['fas', (user.rol_id === 2) ? 'fa-user-minus' : 'fa-user-shield']"></i></button>
                              <button :class="['btn', 'btn-sm', 'me-1', user.activo ? 'btn-outline-warning' : 'btn-outline-success']" @click="toggleUserStatus(user)" :title="user.activo ? 'Desactivar' : 'Activar'"><i :class="['fas', user.activo ? 'fa-ban' : 'fa-check']"></i></button>
                              <button class="btn btn-sm btn-outline-danger" @click="deleteUserPermanently(user)" title="Eliminar Permanentemente"><i class="fas fa-trash"></i></button>
                          </td>
                      </tr>
                  </tbody>
              </table>
          </div>
      </div>

      <div v-if="activeTab === 'foods'" class="card p-4 card-shadow">
          <div class="d-flex justify-content-between align-items-center mb-4">
             <h5 class="fw-bold">Catálogo de Alimentos</h5>
             <button class="btn btn-primary-nb" @click="showAddFoodModal"><i class="fas fa-plus me-1"></i> Agregar</button>
          </div>
           <div class="table-responsive">
              <table class="table table-hover align-middle">
                  <thead class="table-light">
                      <tr>
                          <th style="width: 80px;">Imagen</th>
                          <th>Nombre</th>
                          <th>Kcal</th>
                          <th>Prot. (g)</th>
                          <th>Carb. (g)</th>
                          <th>Costo</th>
                          <th>Estado</th>
                          <th>Acciones</th>
                      </tr>
                  </thead>
                  <tbody>
                      <tr v-for="food in foods" :key="food.id">
                          <td><img :src="food.imagen_url || 'https://via.placeholder.com/50'" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;"></td>
                          <td><div class="fw-bold">{{ food.nombre }}</div></td>
                          <td>{{ food.kcal }}</td>
                          <td>{{ food.proteinas }}</td>
                          <td>{{ food.carbos }}</td>
                          <td>{{ formatCurrency(food.costo) }}</td>
                          <td><span :class="['badge', food.activo ? 'bg-success' : 'bg-danger']">{{ food.activo ? 'Activo' : 'Inactivo' }}</span></td>
                          <td>
                              <button class="btn btn-sm btn-outline-warning me-1" @click="showEditFoodModal(food)"><i class="fas fa-edit"></i></button>
                              <button :class="['btn', 'btn-sm', 'me-1', food.activo ? 'btn-outline-success' : 'btn-outline-danger']" @click="toggleFoodStatus(food)"><i :class="['fas', food.activo ? 'fa-toggle-on' : 'fa-toggle-off']"></i></button>
                              <button class="btn btn-sm btn-outline-danger" @click="deleteFoodPermanently(food)"><i class="fas fa-trash"></i></button>
                          </td>
                      </tr>
                  </tbody>
              </table>
           </div>
      </div>

      <div v-if="activeTab === 'menus'" class="card p-4 card-shadow text-center p-5"><h5 class="fw-bold mb-3">Gestión de Menús</h5><p class="text-muted">Funcionalidad completa en el backend.</p></div>
  </main>
</template>
<style scoped>
.table td, .table th { vertical-align: middle; }
</style>
