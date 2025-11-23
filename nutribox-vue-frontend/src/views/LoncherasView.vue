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
    if (estado === "Confirmada") return "bg-success-subtle text-success border border-success";
    if (estado === "Borrador") return "bg-warning-subtle text-warning-emphasis border border-warning";
    return "bg-secondary-subtle text-secondary";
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
    return date.toLocaleDateString('es-CO', { weekday: 'long', year: 'numeric', month: 'short', day: 'numeric', timeZone: 'UTC' });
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

    // 1. Alerta de items inactivos
    const hasInactive = detail.items.some(item => item.activo === false);
    let alertaHtml = '';

    if (hasInactive) {
        alertaHtml = `
            <div class="alert alert-warning p-2 mb-3 small text-start border-warning">
                <i class="fas fa-exclamation-triangle me-2"></i>
                <strong>Atención:</strong> Contiene alimentos no disponibles.
            </div>
        `;
    }

    // 2. Construcción de la Dirección (NUEVO)
    let direccionHtml = `
        <div class="p-2 bg-light rounded border text-center">
            <small class="text-muted fst-italic">Sin dirección de envío (Recoger en sede)</small>
        </div>`;
        
    if (detail.direccion) {
        direccionHtml = `
            <div class="p-2 bg-white border rounded shadow-sm d-flex align-items-center">
                <div class="bg-danger-subtle text-danger rounded-circle p-2 me-2" style="width: 35px; height: 35px; display: flex; align-items: center; justify-content: center;">
                    <i class="fas fa-map-marker-alt"></i>
                </div>
                <div>
                    <small class="d-block text-muted" style="line-height: 1; font-size: 0.7rem;">Dirección de Entrega</small>
                    <span class="fw-bold text-dark small">${detail.direccion.etiqueta}: ${detail.direccion.direccion}</span>
                </div>
            </div>`;
    }

    // 3. Lista de items
    const itemsList = detail.items.map(item => {
        const isAvailable = item.activo !== false;
        const badge = isAvailable 
            ? `<span class="badge bg-light text-dark border">${item.cantidad}x</span>` 
            : `<span class="badge bg-danger text-white">🚫 NO DISPONIBLE</span>`;
            
        const textClass = isAvailable ? 'text-dark fw-medium' : 'text-muted text-decoration-line-through';
        const iconClass = isAvailable ? 'text-muted' : 'text-danger opacity-50';

        return `<li class="list-group-item d-flex justify-content-between align-items-center border-0 px-0 py-1">
            <span class="${textClass} small"><i class="fas fa-utensils ${iconClass} me-2"></i>${item.nombre}</span>
            ${badge}
         </li>`;
    }).join("");
    
    const modalImage = detail.cover_image || 'https://via.placeholder.com/150?text=Lonchera';

    // 4. Modal
    Swal.fire({
        title: `<span class="text-primary-nb">Lonchera de ${detail.hijo_nombre}</span>`,
        html: `
            ${alertaHtml}
            <div class="text-center position-relative mb-3">
                <img src="${modalImage}" class="rounded-4 shadow-sm" style="width: 100%; height: 140px; object-fit: cover;">
                <div class="position-absolute top-0 end-0 m-2">
                     <span class="badge ${getBadgeClass(detail.estado)} shadow-sm">${detail.estado}</span>
                </div>
            </div>

            <div class="text-start px-1">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <small class="text-muted fw-bold"><i class="far fa-calendar-alt me-1"></i> ${formatDate(detail.fecha)}</small>
                </div>

                <div class="mb-3">
                    ${direccionHtml}
                </div>
                
                <h6 class="fw-bold text-dark border-bottom pb-2 mb-2 small text-uppercase">Alimentos</h6>
                <ul class="list-group list-group-flush mb-3">${itemsList}</ul>

                <div class="bg-light p-3 rounded-3">
                    <div class="d-flex justify-content-between mb-1 small"><span>Calorías:</span> <strong class="text-danger">${detail.total_calorias} kcal</strong></div>
                    <div class="d-flex justify-content-between border-top pt-2 mt-1"><span class="fw-bold">Total:</span> <strong class="text-success fs-5">${formatCurrency(detail.total_costo)}</strong></div>
                </div>
            </div>
        `,
        width: 450,
        confirmButtonColor: "#4CAF50",
        confirmButtonText: "Cerrar",
        customClass: { popup: 'rounded-4' }
    });
}

async function deleteLunchbox(id) {
    if ((await Swal.fire({ 
        title: "¿Eliminar?", 
        text: "Esta acción no se puede deshacer.", 
        icon: 'warning', 
        showCancelButton: true, 
        confirmButtonColor: '#d33',
        cancelButtonColor: '#6c757d',
        confirmButtonText: 'Sí, borrar',
        customClass: { popup: 'rounded-4' }
    })).isConfirmed) {
        try {
            await apiService.delete('/lunchboxes/' + id);
            Swal.fire('Eliminada', 'La lonchera ha sido eliminada.', 'success');
            loadLunchboxes();
        } catch (error) {
            Swal.fire('Error', 'No se pudo eliminar.', 'error');
        }
    }
}

async function confirmLunchbox(id) {
    // 1. Validación de items inactivos con AUTO-FIX
    const lb = lunchboxes.value.find(l => l.id === id);
    
    if (lb && lb.items) {
        const itemsInactivos = lb.items.filter(i => i.activo === false);

        if (itemsInactivos.length > 0) {
            const nombres = itemsInactivos.map(i => `<li>${i.nombre}</li>`).join("");
            
            const result = await Swal.fire({
                title: 'Producto No Disponible',
                html: `
                    <p class="text-muted small">Esta lonchera contiene alimentos que han sido retirados del catálogo:</p>
                    <ul class="text-start text-danger fw-bold mb-3">${nombres}</ul>
                    <p class="fw-medium">¿Deseas quitarlos y confirmar la lonchera?</p>
                `,
                icon: 'warning',
                showCancelButton: true,
                confirmButtonColor: '#FF9800', // Naranja para acción correctiva
                cancelButtonColor: '#6c757d',
                confirmButtonText: 'Sí, corregir y confirmar',
                cancelButtonText: 'Cancelar',
                customClass: { popup: 'rounded-4' }
            });

            if (result.isConfirmed) {
                try {
                    Swal.fire({ title: 'Corrigiendo...', didOpen: () => Swal.showLoading() });
                    
                    // 1. Eliminar los items malos uno por uno
                    for (const item of itemsInactivos) {
                        await apiService.removeLunchboxItem(id, item.alimento_id);
                    }

                    // 2. Ahora sí, confirmar la lonchera limpia
                    await apiService.patch('/lunchboxes/' + id, { estado: "Confirmada" });
                    
                    Swal.fire('¡Solucionado!', 'Lonchera corregida y confirmada.', 'success');
                    loadLunchboxes(); // Recargar tabla
                } catch (error) {
                    Swal.fire('Error', 'No se pudo corregir la lonchera automáticamente.', 'error');
                }
            }
            return; // Detenemos el flujo normal aquí
        }
    }

    // 2. Flujo normal (si todo está bien)
    if ((await Swal.fire({ 
        title: "¿Confirmar?", 
        text: "Quedará lista para entrega.", 
        icon: 'question', 
        showCancelButton: true, 
        confirmButtonColor: '#4CAF50',
        cancelButtonColor: '#6c757d',
        confirmButtonText: 'Sí, confirmar',
        customClass: { popup: 'rounded-4' }
    })).isConfirmed) {
        try {
            await apiService.patch('/lunchboxes/' + id, { estado: "Confirmada" });
            Swal.fire('¡Listo!', 'Lonchera confirmada exitosamente.', 'success');
            loadLunchboxes();
        } catch (error) {
            // Si el backend rechaza (por si acaso), mostramos el error
            Swal.fire('Error', error.message || 'No se pudo confirmar.', 'error');
        }
    }
}

onMounted(() => { loadLunchboxes(); });
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light-subtle">
        
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-5 gap-3">
            <div>
                <h1 class="h3 fw-bold text-dark mb-1">Mis Loncheras</h1>
                <p class="text-muted mb-0">Gestiona el historial y estado de las comidas.</p>
            </div>
            
            <div class="d-flex gap-2 flex-column flex-sm-row bg-white p-2 rounded-4 shadow-sm">
                <select class="form-select border-0 bg-transparent" v-model="filterChild" style="min-width: 150px; cursor: pointer;">
                    <option value="">Todos los hijos</option>
                    <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                </select>
                <div class="vr d-none d-sm-block text-muted my-2"></div>
                <input type="date" class="form-control border-0 bg-transparent" v-model="filterDate" style="min-width: 140px;">
                <div class="vr d-none d-sm-block text-muted my-2"></div>
                <button class="btn btn-light rounded-circle text-muted" @click="clearFilters" title="Limpiar"><i class="fas fa-undo"></i></button>
                <router-link to="/crear-lonchera" class="btn btn-primary-nb text-white rounded-pill px-4 d-flex align-items-center fw-bold shadow-sm-hover">
                    <i class="fas fa-plus me-2"></i> Crear
                </router-link>
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
            <p class="mt-2 text-muted small">Cargando tus loncheras...</p>
        </div>

        <div v-else-if="filteredLunchboxes.length === 0" class="text-center p-5 bg-white rounded-4 shadow-sm border border-dashed">
             <div class="bg-light rounded-circle d-inline-flex p-4 mb-3">
                <i class="fas fa-box-open fa-2x text-muted opacity-50"></i>
             </div>
             <h5 class="fw-bold text-dark">No hay loncheras aquí</h5>
             <p class="text-muted small mb-3">No encontramos resultados con los filtros actuales.</p>
             <router-link to="/crear-lonchera" class="btn btn-outline-primary rounded-pill px-4">Crear Nueva Lonchera</router-link>
        </div>

        <div v-else class="row g-4">
            <div v-for="lb in filteredLunchboxes" :key="lb.id" class="col-md-6 col-lg-4 col-xl-3">
                <div class="card h-100 border-0 shadow-sm card-hover overflow-hidden" style="border-radius: 20px;">
                    
                    <div class="position-relative bg-light" style="height: 160px;">
                        <img v-if="lb.cover_image" :src="lb.cover_image" class="w-100 h-100 object-fit-cover transition-scale">
                        <div v-else class="w-100 h-100 d-flex align-items-center justify-content-center bg-soft-green">
                            <i class="fas fa-utensils text-success opacity-25" style="font-size: 3.5rem;"></i>
                        </div>
                        
                        <div class="position-absolute top-0 end-0 m-3">
                            <span :class="['badge shadow-sm rounded-pill px-3 py-2', getBadgeClass(lb.estado)]">
                                {{ lb.estado }}
                            </span>
                        </div>
                        
                        <div class="position-absolute bottom-0 start-0 w-100 p-3 bg-gradient-overlay text-white">
                            <h5 class="fw-bold mb-0 text-truncate shadow-text">{{ lb.hijo_nombre }}</h5>
                            <small class="opacity-75 text-capitalize">{{ formatDate(lb.fecha) }}</small>
                        </div>
                    </div>

                    <div class="card-body p-3 pt-4">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <div class="d-flex align-items-center text-muted small">
                                <i class="fas fa-layer-group me-2 text-primary-nb"></i>
                                <span>{{ lb.items_count }} items</span>
                            </div>
                            <div class="d-flex align-items-center text-muted small">
                                <i class="fas fa-fire me-2 text-warning"></i>
                                <span>{{ lb.total_calorias }} kcal</span>
                            </div>
                        </div>
                        
                        <div class="d-flex justify-content-between align-items-end border-top pt-3 mt-2">
                            <div>
                                <small class="text-muted d-block" style="font-size: 0.75rem;">Total Estimado</small>
                                <span class="h5 fw-bold text-dark mb-0">{{ formatCurrency(lb.total_costo) }}</span>
                            </div>
                        </div>
                    </div>

                    <div class="card-footer bg-white border-0 p-3 pt-0">
                        <div class="d-grid gap-2 d-flex">
                            <button class="btn btn-light flex-grow-1 rounded-3 fw-medium text-primary" @click="viewDetail(lb.id)">
                                <i class="fas fa-eye me-1"></i> Ver
                            </button>
                            
                            <button v-if="lb.estado === 'Borrador'" 
                                    class="btn btn-success flex-grow-1 rounded-3 fw-medium shadow-sm-hover" 
                                    @click="confirmLunchbox(lb.id)">
                                <i class="fas fa-check"></i>
                            </button>
                            
                            <button class="btn btn-outline-danger rounded-3 px-3" @click="deleteLunchbox(lb.id)">
                                <i class="fas fa-trash-alt"></i>
                            </button>
                        </div>
                    </div>

                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.bg-light-subtle { background-color: #f8f9fa; }
.bg-soft-green { background-color: #e8f5e9; }

.card-hover {
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.card-hover:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 25px rgba(0,0,0,0.08) !important;
}

/* Animación suave en la imagen */
.card-hover:hover .transition-scale {
    transform: scale(1.05);
}
.transition-scale {
    transition: transform 0.5s ease;
}

.bg-gradient-overlay {
    background: linear-gradient(to top, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 100%);
}
.shadow-text { text-shadow: 0 2px 4px rgba(0,0,0,0.3); }

.shadow-sm-hover:hover { box-shadow: 0 4px 10px rgba(76, 175, 80, 0.3) !important; }
.border-dashed { border-style: dashed !important; }

.object-fit-cover { object-fit: cover; }
/* Asegura que los estilos del modal sean correctos */
:deep(.swal2-html-container) .form-label { text-align: left !important; width: 100% !important; margin-bottom: .25rem; }
</style>






