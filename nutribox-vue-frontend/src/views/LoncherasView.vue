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
const filterWeek = ref(''); 

// --- HELPERS DE FECHAS ---
function getWeekNumber(d) {
    d = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
    d.setUTCDate(d.getUTCDate() + 4 - (d.getUTCDay() || 7));
    var yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
    var weekNo = Math.ceil((((d - yearStart) / 86400000) + 1) / 7);
    return weekNo;
}

function getWeekRange(dateObj) {
    const curr = new Date(dateObj);
    const first = curr.getDate() - curr.getDay() + 1; 
    const last = first + 4; 
    const firstDay = new Date(curr.setDate(first));
    const lastDay = new Date(curr.setDate(last));
    const options = { month: 'short', day: 'numeric' };
    return `${firstDay.toLocaleDateString('es-CO', options)} - ${lastDay.toLocaleDateString('es-CO', options)}`;
}

// --- COMPUTED ---
const availableWeeks = computed(() => {
    const weeksMap = new Map();
    lunchboxes.value.forEach(lb => {
        if (filterChild.value && lb.hijo.id !== parseInt(filterChild.value)) return;
        const parts = lb.fecha.split('-');
        const date = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2]));
        const year = date.getFullYear();
        const week = getWeekNumber(date);
        const key = `${year}-W${week}`;
        
        if (!weeksMap.has(key)) {
            weeksMap.set(key, { value: key, label: `Semana ${week}`, range: getWeekRange(date), year: year, week: week });
        }
    });
    return Array.from(weeksMap.values()).sort((a, b) => {
        if (a.year !== b.year) return b.year - a.year;
        return b.week - a.week;
    });
});

const groupedLunchboxes = computed(() => {
    const groups = {};
    const filtered = lunchboxes.value.filter(lb => {
        return filterChild.value ? lb.hijo.id === parseInt(filterChild.value) : true;
    });

    filtered.forEach(lb => {
        const parts = lb.fecha.split('-');
        const date = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2]));
        const year = date.getFullYear();
        const week = getWeekNumber(date);
        const key = `${year}-W${week}`;
        
        if (filterWeek.value && filterWeek.value !== key) return;
        
        if (!groups[key]) {
            groups[key] = { id: key, title: `Semana ${week}`, subtitle: getWeekRange(date), year: year, week: week, items: [] };
        }
        groups[key].items.push(lb);
    });

    return Object.values(groups).sort((a, b) => {
        if (a.year !== b.year) return b.year - a.year;
        return b.week - a.week;
    });
});

const clearFilters = () => { filterChild.value = ''; filterWeek.value = ''; };

function getBadgeClass(estado) {
    if (estado === "Confirmada") return "bg-success text-white shadow-sm";
    if (estado === "Borrador") return "bg-warning text-dark border border-warning";
    return "bg-secondary text-white";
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

        if (userBaseLunchboxes.length === 0) { lunchboxes.value = []; isLoading.value = false; return; }

        const detailedLunchboxesPromises = userBaseLunchboxes.map(lb => apiService.get('/lunchboxes/' + lb.id + '/detail'));
        const detailedLunchboxes = await Promise.all(detailedLunchboxesPromises);

        lunchboxes.value = detailedLunchboxes.map(detail => {
            const mainImageItem = detail.items.find(item => item.imagen_url);
            const mainImageUrl = mainImageItem ? mainImageItem.imagen_url : null;

            return {
                ...detail,
                hijo_nombre: getHijoName(detail.hijo.id),
                items_count: detail.items.length,
                // MAPEO COMPLETO DE NUTRICIÓN PARA EL GRID
                total_calorias: detail.nutricion_total.calorias.toFixed(0),
                total_proteinas: detail.nutricion_total.proteinas.toFixed(0),
                total_carbos: detail.nutricion_total.carbohidratos.toFixed(0),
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

// --- DETALLE ESTÉTICO (IGUAL AL RECETARIO) ---
async function viewDetail(id) {
    const detail = lunchboxes.value.find(lb => lb.id === id);
    if (!detail) return;

    // Alerta Inactivos
    const hasInactive = detail.items.some(item => item.activo === false);
    let alertaHtml = '';
    if (hasInactive) {
        alertaHtml = `<div class="alert alert-warning p-2 mb-3 small text-start border-warning"><i class="fas fa-exclamation-triangle me-2"></i><strong>Atención:</strong> Contiene alimentos no disponibles.</div>`;
    }

    // Dirección Estilizada
    let direccionHtml = `<div class="p-2 bg-light rounded-3 border text-center mb-4"><small class="text-muted fst-italic">Sin envío (Recoger)</small></div>`;
    if (detail.direccion) {
        direccionHtml = `
            <div class="p-2 bg-white border rounded-3 shadow-sm d-flex align-items-center mb-4">
                <div class="bg-info-subtle text-info rounded-circle p-2 me-3" style="width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;">
                    <i class="fas fa-map-marker-alt"></i>
                </div>
                <div class="text-start lh-1">
                    <small class="d-block text-muted text-uppercase" style="font-size: 0.65rem; letter-spacing: 1px;">Destino</small>
                    <span class="fw-bold text-dark small">${detail.direccion.etiqueta}</span>
                    <div class="small text-muted text-truncate" style="max-width: 200px;">${detail.direccion.direccion}</div>
                </div>
            </div>`;
    }

    // Lista Estilo Recetario (Chulitos)
    const itemsList = detail.items.map(item => {
        const isAvailable = item.activo !== false;
        const badge = isAvailable ? `<span class="badge bg-light text-dark border">${item.cantidad}x</span>` : `<span class="badge bg-danger text-white">🚫 NO</span>`;
        const textClass = isAvailable ? 'fw-medium text-secondary' : 'text-muted text-decoration-line-through';
        const iconClass = isAvailable ? 'text-success' : 'text-danger opacity-50';
        const icon = isAvailable ? 'fa-check' : 'fa-times';

        return `<li class="list-group-item d-flex justify-content-between align-items-center border-0 px-0 py-2">
            <span class="${textClass}"><i class="fas ${icon} ${iconClass} me-2"></i>${item.nombre}</span>
            ${badge}
         </li>`;
    }).join("");
    
    const modalImage = detail.cover_image || 'https://via.placeholder.com/400x250?text=Lonchera';

    // HTML DEL MODAL (Diseño Unificado)
    Swal.fire({
        title: `<h4 class="fw-bold text-dark mb-0">Lonchera de <span class="text-primary-nb">${detail.hijo_nombre}</span></h4>`,
        html: `
            ${alertaHtml}
            
            <div class="text-center mb-3 position-relative">
                <img src="${modalImage}" class="rounded-4 shadow w-100" style="height: 200px; object-fit: cover;">
                
                <div class="position-absolute top-0 start-0 m-3">
                     <span class="badge ${getBadgeClass(detail.estado)} shadow-sm px-3 py-2 rounded-pill fw-bold">${detail.estado}</span>
                </div>

                <div class="position-absolute bottom-0 end-0 m-3">
                     <span class="badge bg-white text-success shadow-sm px-3 py-2 rounded-pill fs-6 fw-bold">${formatCurrency(detail.total_costo)}</span>
                </div>
            </div>
            
            <div class="text-center mb-3">
                <p class="text-muted fw-bold mb-0 text-capitalize"><i class="far fa-calendar-alt me-2"></i>${formatDate(detail.fecha)}</p>
            </div>

            <div class="row g-2 mb-3 text-center">
                <div class="col-4">
                    <div class="p-2 bg-light rounded-3 border">
                        <small class="d-block text-muted text-uppercase" style="font-size: 0.65rem;">Calorías</small>
                        <strong class="text-danger"><i class="fas fa-fire me-1"></i>${detail.total_calorias}</strong>
                    </div>
                </div>
                <div class="col-4">
                    <div class="p-2 bg-light rounded-3 border">
                         <small class="d-block text-muted text-uppercase" style="font-size: 0.65rem;">Proteína</small>
                        <strong class="text-primary">${detail.total_proteinas}g</strong>
                    </div>
                </div>
                <div class="col-4">
                    <div class="p-2 bg-light rounded-3 border">
                         <small class="d-block text-muted text-uppercase" style="font-size: 0.65rem;">Carbos</small>
                        <strong class="text-warning-emphasis">${detail.total_carbos}g</strong>
                    </div>
                </div>
            </div>

            ${direccionHtml}

            <div class="text-start">
                <h6 class="fw-bold text-secondary ms-1 mb-2">Alimentos Incluidos</h6>
                <ul class="list-group list-group-flush mb-1">${itemsList}</ul>
            </div>
        `,
        width: 500,
        confirmButtonColor: "#4CAF50",
        confirmButtonText: "Cerrar",
        customClass: { popup: 'rounded-5 p-4' }
    });
}

async function deleteLunchbox(id) {
    if ((await Swal.fire({ title: "¿Eliminar?", text: "Esta acción no se puede deshacer.", icon: 'warning', showCancelButton: true, confirmButtonColor: '#d33', cancelButtonColor: '#6c757d', confirmButtonText: 'Sí, borrar', customClass: { popup: 'rounded-4' } })).isConfirmed) {
        try { await apiService.delete('/lunchboxes/' + id); Swal.fire({ icon: 'success', title: 'Eliminada', toast: true, position: 'top-end', showConfirmButton: false, timer: 2000 }); loadLunchboxes(); } 
        catch (error) { Swal.fire('Error', 'No se pudo eliminar.', 'error'); }
    }
}

async function confirmLunchbox(id) {
    const lb = lunchboxes.value.find(l => l.id === id);
    if (lb && lb.items) {
        const itemsInactivos = lb.items.filter(i => i.activo === false);
        if (itemsInactivos.length > 0) {
            const nombres = itemsInactivos.map(i => `<li>${i.nombre}</li>`).join("");
            const result = await Swal.fire({
                title: 'Producto No Disponible',
                html: `<p class="text-muted small">Esta lonchera contiene alimentos retirados:</p><ul class="text-start text-danger fw-bold mb-3">${nombres}</ul><p class="fw-medium">¿Deseas quitarlos y confirmar?</p>`,
                icon: 'warning', showCancelButton: true, confirmButtonColor: '#FF9800', cancelButtonColor: '#6c757d', confirmButtonText: 'Sí, corregir', cancelButtonText: 'Cancelar', customClass: { popup: 'rounded-5' }
            });
            if (result.isConfirmed) {
                try {
                    Swal.fire({ title: 'Corrigiendo...', didOpen: () => Swal.showLoading() });
                    for (const item of itemsInactivos) { await apiService.removeLunchboxItem(id, item.alimento_id); }
                    await apiService.patch('/lunchboxes/' + id, { estado: "Confirmada" });
                    Swal.fire({ icon: 'success', title: '¡Solucionado!', text: 'Lonchera corregida y confirmada.', confirmButtonColor: '#4CAF50' });
                    loadLunchboxes();
                } catch (error) { Swal.fire('Error', 'No se pudo corregir.', 'error'); }
            }
            return;
        }
    }

    if ((await Swal.fire({ title: "¿Confirmar?", text: "Quedará lista para entrega.", icon: 'question', showCancelButton: true, confirmButtonColor: '#4CAF50', cancelButtonColor: '#6c757d', confirmButtonText: 'Sí, confirmar', customClass: { popup: 'rounded-5' } })).isConfirmed) {
        try {
            await apiService.patch('/lunchboxes/' + id, { estado: "Confirmada" });
            Swal.fire({ icon: 'success', title: '¡Listo!', text: 'Lonchera confirmada.', showConfirmButton: false, timer: 1500 });
            loadLunchboxes();
        } catch (error) { Swal.fire('Error', error.message, 'error'); }
    }
}

onMounted(() => { loadLunchboxes(); });
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light-subtle">
        
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-5 gap-3">
            <div>
                <h1 class="h3 fw-bold text-dark mb-1">Mis Loncheras</h1>
                <p class="text-muted mb-0">Historial organizado por semanas.</p>
            </div>
            
            <div class="d-flex gap-2 flex-column flex-sm-row bg-white p-2 rounded-4 shadow-sm align-items-center">
                <select class="form-select border-0 bg-transparent" v-model="filterChild" style="min-width: 150px; cursor: pointer;">
                    <option value="">Todos los hijos</option>
                    <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                </select>
                <div class="vr d-none d-sm-block text-muted my-2"></div>
                <select class="form-select border-0 bg-transparent" v-model="filterWeek" style="min-width: 180px; cursor: pointer;">
                    <option value="">Todas las semanas</option>
                    <option v-for="opt in availableWeeks" :key="opt.value" :value="opt.value">{{ opt.label }}: {{ opt.range }}</option>
                </select>
                <div class="vr d-none d-sm-block text-muted my-2"></div>
                <button class="btn btn-light rounded-circle text-muted" @click="clearFilters" title="Limpiar Filtros" v-if="filterChild || filterWeek"><i class="fas fa-undo"></i></button>
                <router-link to="/crear-lonchera" class="btn btn-primary-nb text-white rounded-pill px-4 d-flex align-items-center fw-bold shadow-sm-hover"><i class="fas fa-plus me-2"></i> Crear</router-link>
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
            <p class="mt-2 text-muted small">Cargando tus loncheras...</p>
        </div>

        <div v-else-if="groupedLunchboxes.length === 0" class="text-center p-5 bg-white rounded-4 shadow-sm border border-dashed">
             <div class="bg-light rounded-circle d-inline-flex p-4 mb-3"><i class="fas fa-box-open fa-2x text-muted opacity-50"></i></div>
             <h5 class="fw-bold text-dark">No hay resultados</h5>
             <p class="text-muted small mb-3">Intenta cambiar los filtros seleccionados.</p>
             <router-link to="/crear-lonchera" class="btn btn-outline-primary rounded-pill px-4">Crear Nueva Lonchera</router-link>
        </div>

        <div v-else class="lunchbox-feed">
            <div v-for="group in groupedLunchboxes" :key="group.id" class="mb-5 animate-slide-up">
                <div class="d-flex align-items-center mb-3 ps-2">
                    <div class="bg-white shadow-sm text-dark rounded-pill px-3 py-2 border d-flex align-items-center gap-2">
                        <i class="far fa-calendar-alt text-primary-nb"></i>
                        <span class="fw-bold small text-uppercase ls-1">{{ group.title }}</span>
                        <span class="text-muted small border-start ps-2 ms-1">{{ group.subtitle }}</span>
                    </div>
                    <div class="flex-grow-1 border-bottom ms-3 opacity-25"></div>
                </div>

                <div class="row g-4">
                    <div v-for="lb in group.items" :key="lb.id" class="col-12 col-sm-6 col-lg-4 col-xl-3">
                        <div class="card h-100 border-0 shadow-sm card-hover overflow-hidden" style="border-radius: 20px;">
                            <div class="position-relative bg-light" style="height: 150px;">
                                <img v-if="lb.cover_image" :src="lb.cover_image" class="w-100 h-100 object-fit-cover transition-scale">
                                <div v-else class="w-100 h-100 d-flex align-items-center justify-content-center bg-soft-green"><i class="fas fa-utensils text-success opacity-25" style="font-size: 3rem;"></i></div>
                                <div class="position-absolute top-0 end-0 m-2"><span :class="['badge rounded-pill px-3 py-1', getBadgeClass(lb.estado)]" style="font-size: 0.7rem;">{{ lb.estado }}</span></div>
                                <div class="position-absolute bottom-0 start-0 w-100 p-2 bg-gradient-overlay text-white">
                                    <div class="d-flex justify-content-between align-items-end">
                                        <div><small class="d-block opacity-75" style="font-size: 0.7rem;">{{ formatDate(lb.fecha).split(',')[0] }}</small><h6 class="fw-bold mb-0 text-truncate shadow-text">{{ lb.hijo_nombre }}</h6></div>
                                        <span class="fw-bold small bg-white text-dark rounded-pill px-2 shadow-sm">{{ formatCurrency(lb.total_costo) }}</span>
                                    </div>
                                </div>
                            </div>
                            <div class="card-body p-3">
                                <div class="d-flex justify-content-between align-items-center mb-2 pt-1">
                                    <div class="d-flex align-items-center text-muted small"><i class="fas fa-layer-group me-1 text-primary-nb"></i><span>{{ lb.items_count }} items</span></div>
                                    <div class="d-flex align-items-center text-muted small"><i class="fas fa-fire me-1 text-warning"></i><span>{{ lb.total_calorias }} kcal</span></div>
                                </div>
                            </div>
                            <div class="card-footer bg-white border-0 p-2 pt-0 pb-3">
                                <div class="d-flex gap-2">
                                    <button class="btn btn-light btn-sm flex-grow-1 rounded-3 fw-medium text-primary border-0 bg-primary-subtle" @click="viewDetail(lb.id)">Ver</button>
                                    <button v-if="lb.estado === 'Borrador'" class="btn btn-success btn-sm flex-grow-1 rounded-3 fw-medium shadow-sm-hover" @click="confirmLunchbox(lb.id)">Confirmar</button>
                                    <button class="btn btn-light btn-sm text-danger rounded-3 px-2" @click="deleteLunchbox(lb.id)"><i class="fas fa-trash-alt"></i></button>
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
.bg-light-subtle { background-color: #f8f9fa; }
.bg-soft-green { background-color: #e8f5e9; }
.bg-primary-subtle { background-color: #e3f2fd; }
.text-primary-nb { color: #4CAF50; }
.bg-info-subtle { background-color: #e3f2fd; }

.ls-1 { letter-spacing: 0.5px; }

.card-hover { transition: transform 0.2s ease, box-shadow 0.2s ease; }
.card-hover:hover { transform: translateY(-4px); box-shadow: 0 8px 20px rgba(0,0,0,0.06) !important; }
.card-hover:hover .transition-scale { transform: scale(1.05); }
.transition-scale { transition: transform 0.4s ease; }

.bg-gradient-overlay { background: linear-gradient(to top, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0) 100%); }
.shadow-text { text-shadow: 0 2px 4px rgba(0,0,0,0.3); }

.shadow-sm-hover:hover { box-shadow: 0 4px 10px rgba(76, 175, 80, 0.3) !important; }
.border-dashed { border-style: dashed !important; }
.object-fit-cover { object-fit: cover; }

.lunchbox-feed { animation: fadeInUp 0.5s ease-out; }
.animate-slide-up { animation: fadeInUp 0.5s ease-out forwards; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
</style>

