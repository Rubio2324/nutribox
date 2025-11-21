<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';
import LunchboxRow from '@/components/LunchboxRow.vue';

const lunchboxes = ref([]);
const hijos = ref([]);
const isLoading = ref(true);

// --- VARIABLES DE FILTRO ---
const filterChild = ref('');
const filterDate = ref('');

// --- LÓGICA DE FILTRADO ---
const filteredLunchboxes = computed(() => {
    return lunchboxes.value.filter(lb => {
        // Filtro por Hijo
        const matchesChild = filterChild.value ? lb.hijo.id === parseInt(filterChild.value) : true;
        // Filtro por Fecha
        const matchesDate = filterDate.value ? lb.fecha === filterDate.value : true;
        
        return matchesChild && matchesDate;
    });
});

const clearFilters = () => {
    filterChild.value = '';
    filterDate.value = '';
};

function getBadgeClass(estado) {
    if (estado === "Confirmada") return "bg-success";
    if (estado === "Borrador") return "bg-warning text-dark";
    return "bg-secondary";
}

function formatCurrency(value) {
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0 }).format(value);
}

function getHijoName(hijoId) {
    const hijo = hijos.value.find(h => h.id === hijoId);
    return hijo ? hijo.nombre : 'Hijo #' + hijoId;
}

function formatDate(dateString) {
    const parts = dateString.split('-');
    const date = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2]));
    return date.toLocaleDateString('es-CO', { year: 'numeric', month: 'short', day: 'numeric', timeZone: 'UTC' });
}

async function loadLunchboxes() {
    isLoading.value = true;
    const user = getUserDetail();
    if (!user) { authService.logout(); return; }

    try {
        hijos.value = await apiService.get('/children?usuario_id=' + user.id);
        const hijoIds = hijos.value.map(h => h.id);
        const allBaseLunchboxes = await apiService.get('/lunchboxes');

        const userBaseLunchboxes = allBaseLunchboxes.filter(lb => 
            hijoIds.includes(lb.hijo_id) && !lb.es_predeterminada
        );

        if (userBaseLunchboxes.length === 0) {
            lunchboxes.value = []; isLoading.value = false; return;
        }

        const detailedLunchboxesPromises = userBaseLunchboxes.map(lb => apiService.get('/lunchboxes/' + lb.id + '/detail'));
        const detailedLunchboxes = await Promise.all(detailedLunchboxesPromises);

        lunchboxes.value = detailedLunchboxes.map(detail => ({
            ...detail,
            hijo_nombre: getHijoName(detail.hijo.id),
            items_count: detail.items.length,
            total_calorias: detail.nutricion_total.calorias.toFixed(0),
            total_costo: detail.nutricion_total.costo_total
        }));
        
        // Ordenar por fecha descendente por defecto
        lunchboxes.value.sort((a, b) => new Date(b.fecha) - new Date(a.fecha));

        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        if (!error.message.includes("401")) Swal.fire('Error', error.message, 'error');
    }
}

async function viewDetail(id) {
    const detail = lunchboxes.value.find(lb => lb.id === id);
    if (!detail) return;

    const itemsList = detail.items.map(item => `<li class="list-group-item d-flex justify-content-between"><span>${item.nombre}</span><span class="badge bg-light text-dark">${item.cantidad}x</span></li>`).join("");
    
    Swal.fire({
        title: `Lonchera de ${detail.hijo_nombre}`,
        html: `<div class="text-start"><p><strong>Fecha:</strong> ${formatDate(detail.fecha)}</p><h6>Alimentos:</h6><ul class="list-group mb-3">${itemsList}</ul><p class="text-end fw-bold">Total: ${formatCurrency(detail.total_costo)}</p></div>`,
        confirmButtonColor: "#4CAF50"
    });
}

async function deleteLunchbox(id) {
    if ((await Swal.fire({ title: "¿Eliminar?", icon: 'warning', showCancelButton: true, confirmButtonColor: '#d33' })).isConfirmed) {
        await apiService.delete('/lunchboxes/' + id);
        loadLunchboxes();
    }
}

async function confirmLunchbox(id) {
    if ((await Swal.fire({ title: "¿Confirmar?", text: "Contará para estadísticas.", icon: 'question', showCancelButton: true, confirmButtonColor: '#4CAF50' })).isConfirmed) {
        await apiService.patch('/lunchboxes/' + id, { estado: "Confirmada" });
        loadLunchboxes();
    }
}

onMounted(() => { loadLunchboxes(); });
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="dashboard-header mb-4">
            <h1 class="h3">Mis Loncheras</h1>
            <p class="text-muted">Historial de todas tus loncheras</p>
        </div>

        <div class="card p-3 mb-4 card-shadow border-0">
            <div class="row g-2 align-items-end">
                <div class="col-md-5">
                    <label class="form-label small text-muted fw-bold">Filtrar por Hijo</label>
                    <select class="form-select" v-model="filterChild">
                        <option value="">Todos los hijos</option>
                        <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                    </select>
                </div>
                <div class="col-md-5">
                    <label class="form-label small text-muted fw-bold">Filtrar por Fecha</label>
                    <input type="date" class="form-control" v-model="filterDate">
                </div>
                <div class="col-md-2">
                    <button class="btn btn-outline-secondary w-100" @click="clearFilters" title="Limpiar filtros">
                        <i class="fas fa-undo"></i> Limpiar
                    </button>
                </div>
            </div>
        </div>

        <div class="card p-4 card-shadow border-0">
            <div v-if="isLoading" class="text-center p-5"><i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i><p class="mt-2">Cargando...</p></div>

            <div v-else-if="filteredLunchboxes.length === 0" class="text-center p-5 text-muted">
                 <i class="fas fa-box-open fa-3x mb-3 opacity-50"></i>
                 <p>No se encontraron loncheras con estos filtros.</p>
            </div>

            <div v-else class="table-responsive">
                <table class="table table-hover align-middle">
                    <thead class="table-light">
                        <tr><th>Fecha</th><th>Hijo</th><th>Estado</th><th>Items</th><th>Calorías</th><th>Costo</th><th>Acciones</th></tr>
                    </thead>
                    <tbody>
                        <LunchboxRow v-for="lb in filteredLunchboxes" :key="lb.id" :lunchbox="lb" :formatCurrency="formatCurrency" :formatDate="formatDate" @view-detail="viewDetail" @delete-lunchbox="deleteLunchbox" @confirm-lunchbox="confirmLunchbox" />
                    </tbody>
                </table>
            </div>
        </div>
    </main>
</template>
