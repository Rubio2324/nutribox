<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';

const lunchboxes = ref([]);
const hijos = ref([]);
const isLoading = ref(true);

// --- VARIABLES DE FILTRO ---
const filterChild = ref('');
const filterDate = ref('');

// --- LÓGICA DE FILTRADO ---
const filteredLunchboxes = computed(() => {
    return lunchboxes.value.filter(lb => {
        const matchesChild = filterChild.value ? lb.hijo.id === parseInt(filterChild.value) : true;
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

        lunchboxes.value = detailedLunchboxes.map(detail => {
            const mainImageItem = detail.items.find(item => item.imagen_url);
            const mainImageUrl = mainImageItem ? mainImageItem.imagen_url : null;

            return {
                ...detail,
                hijo_nombre: getHijoName(detail.hijo.id),
                items_count: detail.items.length,
                total_calorias: detail.nutricion_total.calorias.toFixed(0),
                total_costo: detail.nutricion_total.costo_total,
                cover_image: mainImageUrl 
            };
        });
        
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

    const itemsList = detail.items.map(item => 
        `<li class="list-group-item d-flex justify-content-between align-items-center">
            <span>${item.nombre}</span>
            <span class="badge bg-light text-dark">${item.cantidad}x - ${(item.kcal * item.cantidad).toFixed(0)} kcal</span>
         </li>`
    ).join("");
    
    const modalImage = detail.cover_image || 'https://via.placeholder.com/150?text=Lonchera';

    Swal.fire({
        title: `Detalle: Lonchera de ${detail.hijo_nombre}`,
        html: `
            <div class="text-center">
                <img src="${modalImage}" alt="Lonchera" style="width: 150px; height: 150px; object-fit: cover; border-radius: 8px; margin-bottom: 1rem;">
            </div>
            <div class="text-start mt-3">
                <p class="text-muted">
                    <i class="far fa-calendar-alt me-1"></i> Fecha: ${formatDate(detail.fecha)} <br>
                    <span class="badge ${getBadgeClass(detail.estado)} mt-1">${detail.estado}</span>
                </p>
                
                <h5 class="mt-4 mb-2 border-bottom pb-2">Alimentos Incluidos (${detail.items.length})</h5>
                <ul class="list-group list-group-flush">${itemsList}</ul>

                <h5 class="mt-4 mb-2 border-bottom pb-2">Nutrición y Costo Total</h5>
                <ul class="list-group list-group-flush">
                    <li class="list-group-item d-flex justify-content-between px-0">
                        Calorías: <strong class="text-danger">${detail.total_calorias} kcal</strong>
                    </li>
                    <li class="list-group-item d-flex justify-content-between px-0">
                        Proteínas: <strong>${detail.nutricion_total.proteinas.toFixed(1)} g</strong>
                    </li>
                    <li class="list-group-item d-flex justify-content-between px-0">
                        Carbohidratos: <strong>${detail.nutricion_total.carbohidratos.toFixed(1)} g</strong>
                    </li>
                    <li class="list-group-item d-flex justify-content-between px-0">
                        Costo Total: <strong>${formatCurrency(detail.total_costo)}</strong>
                    </li>
                </ul>
            </div>
        `,
        width: 600,
        confirmButtonColor: "#4CAF50",
        confirmButtonText: "Cerrar"
    });
}

async function deleteLunchbox(id) {
    if ((await Swal.fire({ 
        title: "¿Eliminar Lonchera?", 
        text: "Esta acción no se puede deshacer.", 
        icon: 'warning', 
        showCancelButton: true, 
        confirmButtonColor: '#d33',
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar'
    })).isConfirmed) {
        try {
            await apiService.delete('/lunchboxes/' + id);
            Swal.fire('Eliminada', 'La lonchera ha sido eliminada.', 'success');
            loadLunchboxes();
        } catch (error) {
            Swal.fire('Error', 'No se pudo eliminar la lonchera.', 'error');
        }
    }
}

async function confirmLunchbox(id) {
    if ((await Swal.fire({ 
        title: "¿Confirmar Lonchera?", 
        text: "Al confirmar, quedará lista para entrega y contará para las estadísticas.", 
        icon: 'question', 
        showCancelButton: true, 
        confirmButtonColor: '#4CAF50',
        confirmButtonText: 'Sí, confirmar',
        cancelButtonText: 'Cancelar'
    })).isConfirmed) {
        try {
            await apiService.patch('/lunchboxes/' + id, { estado: "Confirmada" });
            Swal.fire('Confirmada', 'Lonchera confirmada exitosamente.', 'success');
            loadLunchboxes();
        } catch (error) {
            Swal.fire('Error', 'No se pudo confirmar la lonchera.', 'error');
        }
    }
}

onMounted(() => { loadLunchboxes(); });
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-5 gap-3">
            <div>
                <h1 class="h3 fw-bold text-dark mb-1">Mis Loncheras</h1>
                <p class="text-muted mb-0">Historial de todas tus loncheras.</p>
            </div>
            
            <div class="d-flex gap-2 flex-column flex-sm-row">
                <select class="form-select card-shadow border-0 py-2 rounded-3" v-model="filterChild" style="min-width: 180px; cursor: pointer;">
                    <option value="">Todos los hijos</option>
                    <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                </select>

                <input type="date" class="form-control card-shadow border-0 py-2 rounded-3" v-model="filterDate" style="min-width: 150px;">

                <button class="btn btn-light card-shadow border-0 text-muted px-3 rounded-3" @click="clearFilters" title="Limpiar filtros">
                    <i class="fas fa-undo"></i>
                </button>

                <router-link to="/crear-lonchera" class="btn btn-primary-nb text-white px-3 rounded-3 shadow-sm d-flex align-items-center">
                    <i class="fas fa-plus me-2"></i> Crear
                </router-link>
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i>
            <p class="mt-2">Cargando loncheras...</p>
        </div>

        <div v-else-if="filteredLunchboxes.length === 0" class="text-center p-5 text-muted card card-shadow border-0 rounded-3">
             <i class="fas fa-box-open fa-3x mb-3 opacity-50"></i>
             <p class="mb-3">No se encontraron loncheras con estos filtros.</p>
             <router-link to="/crear-lonchera" class="btn btn-primary-nb mt-2 px-4 rounded-pill">Crear Nueva Lonchera</router-link>
        </div>

        <div v-else class="row g-4">
            <div v-for="lb in filteredLunchboxes" :key="lb.id" class="col-md-4">
                <div class="card h-100 card-shadow border-0 card-hover" style="border-radius: 16px; transition: all 0.2s;">
                    <div class="position-relative text-center bg-light" style="height: 150px; display: flex; align-items: center; justify-content: center; overflow: hidden; border-top-left-radius: 16px; border-top-right-radius: 16px;">
                        
                        <img v-if="lb.cover_image" :src="lb.cover_image" alt="Alimento" style="width: 100%; height: 100%; object-fit: cover;">
                        
                        <i v-else class="fas fa-utensils text-muted opacity-25" style="font-size: 4rem;"></i>
                        
                        <div class="position-absolute top-0 end-0 m-2">
                            <span :class="['badge', getBadgeClass(lb.estado), 'shadow-sm']">{{ lb.estado }}</span>
                        </div>
                    </div>

                    <div class="card-body d-flex flex-column p-4">
                        <h5 class="card-title fw-bold mb-1 text-dark">{{ lb.hijo_nombre }}</h5>
                        <p class="text-muted small mb-3"><i class="far fa-calendar-alt me-1"></i> {{ formatDate(lb.fecha) }}</p>
                        
                        <div class="mb-3">
                            <p class="card-text mb-1 small text-muted">
                                <i class="fas fa-layer-group me-1"></i> {{ lb.items_count }} alimentos
                            </p>
                            <p class="card-text mb-1 small text-muted">
                                <i class="fas fa-fire me-1"></i> {{ lb.total_calorias }} kcal
                            </p>
                        </div>

                        <div class="mt-auto pt-3 border-top">
                            <div class="d-flex justify-content-between align-items-center mb-3">
                                <span class="text-muted small">Total Estimado</span>
                                <h5 class="fw-bold text-success mb-0">{{ formatCurrency(lb.total_costo) }}</h5>
                            </div>
                            
                            <div class="d-grid gap-2">
                                <button class="btn btn-outline-primary btn-sm rounded-3" @click="viewDetail(lb.id)">
                                    Ver Detalle
                                </button>
                                
                                <div class="d-flex gap-2">
                                    <button 
                                        v-if="lb.estado === 'Borrador'"
                                        class="btn btn-success btn-sm flex-grow-1 rounded-3" 
                                        @click="confirmLunchbox(lb.id)"
                                        title="Confirmar Lonchera"
                                    >
                                        <i class="fas fa-check me-1"></i> Confirmar
                                    </button>
                                    
                                    <button 
                                        class="btn btn-outline-danger btn-sm rounded-3" 
                                        :class="{ 'flex-grow-1': lb.estado !== 'Borrador' }"
                                        @click="deleteLunchbox(lb.id)"
                                        title="Eliminar"
                                    >
                                        <i class="fas fa-trash"></i>
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.card-shadow {
    box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}
.card-hover:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 20px rgba(0,0,0,0.1) !important;
}
/* Asegura que los estilos del modal sean correctos */
:deep(.swal2-html-container) .form-label { text-align: left !important; width: 100% !important; margin-bottom: .25rem; }
</style>
