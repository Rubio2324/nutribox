<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import ChildCard from '@/components/ChildCard.vue';
import authService from '@/services/auth.service';

const hijos = ref([]);
const userData = ref(null);
const isLoading = ref(true);
const searchTerm = ref(''); // <-- VARIABLE DEL BUSCADOR

// --- FILTRO COMPUTADO ---
const filteredHijos = computed(() => {
    if (!searchTerm.value) return hijos.value;
    const lowerTerm = searchTerm.value.toLowerCase();
    return hijos.value.filter(h => h.nombre.toLowerCase().includes(lowerTerm));
});

const fetchHijos = async () => {
  isLoading.value = true;
  userData.value = getUserDetail();
  if (!userData.value) {
    authService.logout();
    return;
  }
  
  try {
    const childrenList = await apiService.get('/children?usuario_id=' + userData.value.id);
    const childrenDetailsPromises = childrenList.map(hijo => 
      apiService.get('/children/' + hijo.id + '/detail')
    );
    const detailedChildren = await Promise.all(childrenDetailsPromises);
    
    hijos.value = detailedChildren.map(detail => ({
        id: detail.id,
        nombre: detail.nombre,
        restricciones_count: detail.restricciones.length,
        loncheras_activas: detail.loncheras_recientes.filter(l => l.estado !== 'Archivada').length
    }));
    
    isLoading.value = false;
  } catch (error) {
    isLoading.value = false;
    Swal.fire('Error', error.message || 'No se pudieron cargar los hijos.', 'error');
  }
};

const showAddChildModal = async () => {
    const { value: nombre } = await Swal.fire({
        title: "Agregar Hijo",
        input: "text",
        inputLabel: "Nombre del hijo",
        inputPlaceholder: "Ej: Juan Perez",
        showCancelButton: true,
        confirmButtonColor: "#4CAF50",
        cancelButtonColor: "#DC3545",
        confirmButtonText: "Agregar",
        cancelButtonText: "Cancelar",
        inputValidator: (value) => { if (!value) return "Debes ingresar un nombre"; }
    });
    
    if (nombre) {
        try {
            Swal.showLoading();
            await apiService.post('/children', { nombre, usuario_id: userData.value.id });
            Swal.close();
            Swal.fire('Exito', 'Hijo agregado', 'success');
            await fetchHijos(); 
        } catch (error) {
            Swal.close();
            Swal.fire('Error', error.message, 'error');
        }
    }
};

const deleteHijo = async (id) => {
    if ((await Swal.fire({ title: "Eliminar hijo", text: "Se eliminará al hijo y sus loncheras.", icon: 'warning', showCancelButton: true, confirmButtonColor: '#d33' })).isConfirmed) {
        try { await apiService.delete('/children/' + id); Swal.fire('Exito', 'Eliminado', 'success'); await fetchHijos(); }
        catch (error) { Swal.fire('Error', error.message, 'error'); }
    }
};

const viewHijoDetail = async (id) => {
    const hijo = hijos.value.find(h => h.id === id);
    if (!hijo) return;
    try {
        Swal.showLoading();
        const detail = await apiService.get('/children/' + id + '/detail');
        Swal.close();
        const restriccionesList = detail.restricciones.length > 0 ? detail.restricciones.map(r => '<li class="list-group-item py-1">' + r.tipo.toUpperCase() + ': ' + (r.alimento_nombre || r.texto) + '</li>').join("") : '<li class="list-group-item text-muted">Sin restricciones.</li>';
        Swal.fire({
            title: detail.nombre,
            html: `<div class="text-start"><h5 class="mt-3">Restricciones</h5><ul class="list-group list-group-flush mb-3">${restriccionesList}</ul><a href="/restricciones?hijoId=${detail.id}" class="btn btn-sm btn-outline-primary w-100">Gestionar</a></div>`,
            confirmButtonColor: "#4CAF50"
        });
    } catch (error) { Swal.close(); }
};

onMounted(() => { fetchHijos(); });
</script>

<template>
  <main class="flex-grow-1 p-4 bg-light">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <div><h1 class="h3">Mis Hijos</h1><p class="text-muted">Gestiona la información de tus hijos</p></div>
        <button class="btn btn-primary-nb" @click="showAddChildModal"><i class="fas fa-plus me-1"></i> Agregar Hijo</button>
    </div>

    <div class="card p-3 mb-4 card-shadow border-0">
        <div class="input-group">
            <span class="input-group-text bg-white border-end-0"><i class="fas fa-search text-muted"></i></span>
            <input type="text" class="form-control border-start-0 ps-0" placeholder="Buscar hijo por nombre..." v-model="searchTerm">
        </div>
    </div>

    <div v-if="isLoading" class="text-center p-5"><i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i></div>

    <div v-else-if="filteredHijos.length === 0" class="text-center p-5 text-muted">
        <div v-if="searchTerm">No se encontraron hijos con "{{ searchTerm }}"</div>
        <div v-else>
            <i class="fas fa-child fa-3x mb-3"></i><p>No tienes hijos registrados.</p>
            <button class="btn btn-primary-nb" @click="showAddChildModal">Agregar Primero</button>
        </div>
    </div>

    <div v-else class="row g-4">
      <div v-for="hijo in filteredHijos" :key="hijo.id" class="col-lg-4 col-md-6">
        <ChildCard :hijo="hijo" @view-detail="viewHijoDetail" @delete-hijo="deleteHijo" />
      </div>
    </div>
  </main>
</template>
