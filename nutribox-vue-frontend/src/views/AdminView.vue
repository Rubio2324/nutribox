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
    const newStatus = !user.activo;
    const actionText = newStatus ? "Activar" : "Desactivar";
    try {
        Swal.showLoading();
        await apiService.updateUser(user.id, { activo: newStatus });
        Swal.close();
        // No mostramos alerta invasiva, solo actualizamos la tabla
        const toast = Swal.mixin({ toast: true, position: 'top-end', showConfirmButton: false, timer: 3000, timerProgressBar: true });
        toast.fire({ icon: 'success', title: `Usuario ${actionText.toLowerCase()}do` });
        await loadUsers();
    } catch (error) {
        Swal.close();
        Swal.fire('Error', error.message || 'No se pudo cambiar el estado', 'error');
    }
}

async function deleteUserPermanently(user) {
    const result = await Swal.fire({
        title: '¿Eliminar Permanentemente?',
        text: `Esta acción borrará a ${user.nombre} y todos sus datos (hijos, loncheras, etc). NO SE PUEDE DESHACER.`,
        icon: 'error',
        showCancelButton: true,
        confirmButtonColor: '#d33',
        cancelButtonColor: '#3085d6',
        confirmButtonText: 'Sí, eliminar definitivamente'
    });

    if (result.isConfirmed) {
        try {
            Swal.fire({ title: 'Eliminando...', allowOutsideClick: false, didOpen: () => Swal.showLoading() });
            await apiService.deleteUserHard(user.id);
            Swal.close();
            Swal.fire('Eliminado', 'El usuario ha sido eliminado permanentemente.', 'success');
            await loadUsers();
        } catch (error) {
            Swal.close();
            Swal.fire('Error', error.message || 'No se pudo eliminar el usuario', 'error');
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
            <label for="swal-nombre" class="form-label text-start w-100">Nombre</label>
            <input id="swal-nombre" class="form-control" placeholder="Nombre del alimento" required>
            <label for="swal-kcal" class="form-label text-start w-100 mt-2">Calorías (kcal)</label>
            <input id="swal-kcal" type="number" step="0.1" class="form-control" placeholder="Calorías (kcal)" required>
            <label for="swal-proteinas" class="form-label text-start w-100 mt-2">Proteínas (g)</label>
            <input id="swal-proteinas" type="number" step="0.1" class="form-control" placeholder="Proteínas (g)" required>
            <label for="swal-carbos" class="form-label text-start w-100 mt-2">Carbohidratos (g)</label>
            <input id="swal-carbos" type="number" step="0.1" class="form-control" placeholder="Carbohidratos (g)" required>
            <label for="swal-costo" class="form-label text-start w-100 mt-2">Costo Unitario (COP)</label>
            <input id="swal-costo" type="number" step="1" class="form-control" placeholder="Costo Unitario (COP)" value="0" required>
            <label for="swal-imagen-url" class="form-label text-start w-100 mt-2">URL de Imagen</label>
            <input id="swal-imagen-url" class="form-control" placeholder="https://ejemplo.com/imagen.png (opcional)">
        `,
        focusConfirm: false,
        showCancelButton: true,
        confirmButtonColor: "#4CAF50",
        cancelButtonColor: "#DC3545",
        confirmButtonText: "Guardar Alimento",
        preConfirm: () => {
            const nombre = document.getElementById("swal-nombre").value;
            const kcal = parseFloat(document.getElementById("swal-kcal").value);
            const proteinas = parseFloat(document.getElementById("swal-proteinas").value);
            const carbos = parseFloat(document.getElementById("swal-carbos").value);
            const costo = parseFloat(document.getElementById("swal-costo").value);
            const imagen_url = document.getElementById("swal-imagen-url").value || null;
            if (!nombre || isNaN(kcal) || isNaN(proteinas) || isNaN(carbos) || isNaN(costo)) {
                Swal.showValidationMessage("Todos los campos numéricos y nombre son requeridos."); return false;
            }
            return { nombre, kcal, proteinas, carbos, costo, imagen_url, activo: true };
        }
    });

    if (formValues) {
        try {
            Swal.fire({ title: 'Guardando...', allowOutsideClick: false, didOpen: () => Swal.showLoading() });
            await apiService.post('/foods', formValues);
            Swal.close();
            Swal.fire('¡Éxito!', 'Alimento agregado correctamente', 'success');
            await loadFoods();
        } catch (error) {
            Swal.close();
            Swal.fire('Error', error.message, 'error');
        }
    }
};

const showEditFoodModal = async (foodToEdit) => {
    if (!foodToEdit) return;
    const { value: formValues } = await Swal.fire({
        title: "Editar Alimento",
        html: `
            <label for="swal-nombre" class="form-label text-start w-100">Nombre</label>
            <input id="swal-nombre" class="form-control" value="${foodToEdit.nombre}" required>
            <label for="swal-kcal" class="form-label text-start w-100 mt-2">Calorías</label>
            <input id="swal-kcal" type="number" step="0.1" class="form-control" value="${foodToEdit.kcal}" required>
            <label for="swal-proteinas" class="form-label text-start w-100 mt-2">Proteínas</label>
            <input id="swal-proteinas" type="number" step="0.1" class="form-control" value="${foodToEdit.proteinas}" required>
            <label for="swal-carbos" class="form-label text-start w-100 mt-2">Carbohidratos</label>
            <input id="swal-carbos" type="number" step="0.1" class="form-control" value="${foodToEdit.carbos}" required>
            <label for="swal-costo" class="form-label text-start w-100 mt-2">Costo</label>
            <input id="swal-costo" type="number" step="1" class="form-control" value="${foodToEdit.costo}" required>
            <label for="swal-imagen-url" class="form-label text-start w-100 mt-2">URL Imagen</label>
            <input id="swal-imagen-url" class="form-control" value="${foodToEdit.imagen_url || ''}">
        `,
        focusConfirm: false,
        showCancelButton: true,
        confirmButtonText: "Guardar",
        preConfirm: () => {
            return {
                nombre: document.getElementById("swal-nombre").value,
                kcal: parseFloat(document.getElementById("swal-kcal").value),
                proteinas: parseFloat(document.getElementById("swal-proteinas").value),
                carbos: parseFloat(document.getElementById("swal-carbos").value),
                costo: parseFloat(document.getElementById("swal-costo").value),
                imagen_url: document.getElementById("swal-imagen-url").value || null
            };
        }
    });

    if (formValues) {
        try {
            Swal.fire({ title: 'Actualizando...', allowOutsideClick: false, didOpen: () => Swal.showLoading() });
            await apiService.patch('/foods/' + foodToEdit.id, formValues);
            Swal.close();
            Swal.fire('¡Éxito!', 'Alimento actualizado', 'success');
            await loadFoods();
        } catch (error) {
            Swal.close();
            Swal.fire('Error', error.message, 'error');
        }
    }
};

const toggleFoodStatus = async (food) => {
    try {
        await apiService.patch('/foods/' + food.id, { activo: !food.activo });
        Swal.fire('Estado Cambiado', '', 'success');
        await loadFoods();
    } catch (error) {
        Swal.fire('Error', error.message, 'error');
    }
};

async function loadPredeterminedMenus() {
    isLoadingMenus.value = true;
    try {
        predeterminedMenus.value = await apiService.get('/menus-predeterminados');
        isLoadingMenus.value = false;
    } catch (error) {
        isLoadingMenus.value = false;
    }
}
const showAddPredeterminedMenuModal = async () => { Swal.fire('Info', 'Funcionalidad completa en la versión final.', 'info'); };
const showEditPredeterminedMenuItemsModal = async (menu) => { Swal.fire('Info', 'Funcionalidad completa en la versión final.', 'info'); };
const deletePredeterminedMenu = async (id) => { Swal.fire('Info', 'Funcionalidad completa en la versión final.', 'info'); };

onMounted(async () => {
    if (!isUserAdmin.value) {
        Swal.fire('Acceso Denegado', 'Solo administradores.', 'error');
        authService.logout();
        return;
    }
    await loadMemberships();
    loadUsers();
    loadFoods();
    loadPredeterminedMenus();
});
</script>

<template>
  <main class="flex-grow-1 p-4 bg-light">
      <div class="dashboard-header mb-4 d-flex justify-content-between align-items-center">
          <div>
              <h1 class="h3 text-danger fw-bold">Panel de Administración</h1>
              <p class="text-muted">Gestión integral de la plataforma.</p>
          </div>
      </div>

      <ul class="nav nav-tabs mb-4">
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'users' }" href="#" @click.prevent="activeTab = 'users'"><i class="fas fa-users me-2"></i> Usuarios</a></li>
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'foods' }" href="#" @click.prevent="activeTab = 'foods'"><i class="fas fa-utensils me-2"></i> Alimentos</a></li>
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'menus' }" href="#" @click.prevent="activeTab = 'menus'"><i class="fas fa-book-open me-2"></i> Menús Predet.</a></li>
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
                      <tr>
                          <th>ID</th><th>Nombre</th><th>Email</th><th>Rol</th><th>Estado</th><th>Membresía</th><th>Acciones</th>
                      </tr>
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
                            <select 
                                class="form-select form-select-sm" 
                                style="min-width: 120px;"
                                :value="user.membresia_id"
                                @change="updateUserPlan(user, parseInt($event.target.value))"
                            >
                                <option v-for="m in memberships" :key="m.id" :value="m.id">{{ m.tipo }}</option>
                            </select>
                          </td>
                          <td>
                              <button 
                                :class="['btn', 'btn-sm', 'me-1', user.activo ? 'btn-outline-warning' : 'btn-outline-success']"
                                @click="toggleUserStatus(user)"
                                :title="user.activo ? 'Desactivar Usuario' : 'Activar Usuario'"
                              >
                                <i :class="['fas', user.activo ? 'fa-ban' : 'fa-check']"></i>
                              </button>
                              
                              <button 
                                class="btn btn-sm btn-outline-danger"
                                @click="deleteUserPermanently(user)"
                                title="Eliminar Permanentemente"
                              >
                                <i class="fas fa-trash"></i>
                              </button>
                          </td>
                      </tr>
                  </tbody>
              </table>
          </div>
      </div>
      
      <div v-if="activeTab === 'foods'" class="card p-4 card-shadow">
          <div class="d-flex justify-content-between align-items-center mb-4">
             <h5 class="fw-bold">Catálogo de Alimentos</h5>
             <button class="btn btn-primary-nb" @click="showAddFoodModal"><i class="fas fa-plus me-1"></i> Agregar Alimento</button>
          </div>
           <div class="table-responsive">
              <table class="table table-hover align-middle">
                  <thead><tr><th style="width: 80px;">Imagen</th><th>Nombre</th><th>Kcal</th><th>Costo</th><th>Estado</th><th>Acciones</th></tr></thead>
                  <tbody>
                      <tr v-for="food in foods" :key="food.id">
                          <td><img :src="food.imagen_url || 'https://via.placeholder.com/50'" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;"></td>
                          <td>{{ food.nombre }}</td>
                          <td>{{ food.kcal }}</td>
                          <td>{{ formatCurrency(food.costo) }}</td>
                          <td><span :class="['badge', food.activo ? 'bg-success' : 'bg-danger']">{{ food.activo ? 'Activo' : 'Inactivo' }}</span></td>
                          <td>
                              <button class="btn btn-sm btn-outline-warning me-1" @click="showEditFoodModal(food)"><i class="fas fa-edit"></i></button>
                              <button class="btn btn-sm btn-outline-danger" @click="toggleFoodStatus(food)"><i class="fas fa-toggle-on"></i></button>
                          </td>
                      </tr>
                  </tbody>
              </table>
           </div>
      </div>

      <div v-if="activeTab === 'menus'" class="card p-4 card-shadow text-center p-5">
           <h5 class="fw-bold mb-3">Gestión de Menús</h5>
           <p class="text-muted">La gestión de menús se mantiene funcional en el backend.</p>
      </div>

  </main>
</template>

<style scoped>
.table td, .table th { vertical-align: middle; }
:deep(.swal2-html-container) .form-label {
    text-align: left !important;
    width: 100% !important;
    margin-bottom: .25rem;
}
</style>
