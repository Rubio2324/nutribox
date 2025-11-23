<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail, hasRequiredMembership } from '@/utils/user';
import authService from '@/services/auth.service';
import { useRouter } from 'vue-router';

const router = useRouter();
const menus = ref([]);
const isLoading = ref(true);
const searchTerm = ref('');

const canAccessPage = computed(() => hasRequiredMembership('Free')); 
const canAddMenu = computed(() => hasRequiredMembership('Estandar'));

// --- AGRUPACIÓN POR SECCIONES ---
const menusBySection = computed(() => {
    const groups = {};
    
    // Filtrar primero por búsqueda
    const filtered = menus.value.filter(m => 
        m.nombre.toLowerCase().includes(searchTerm.value.toLowerCase()) || 
        m.seccion.toLowerCase().includes(searchTerm.value.toLowerCase())
    );

    filtered.forEach(menu => {
        const section = menu.seccion || 'Otros';
        if (!groups[section]) {
            groups[section] = [];
        }
        groups[section].push(menu);
    });

    // Ordenar secciones (Recomendados primero)
    const ordered = {};
    const priority = ['Recomendados', 'Bogotano', 'Vegetariano', 'Altos en Proteína'];
    
    priority.forEach(key => {
        if (groups[key]) {
            ordered[key] = groups[key];
            delete groups[key];
        }
    });
    
    // Agregar el resto
    Object.assign(ordered, groups);
    return ordered;
});

function formatCurrency(value) {
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0 }).format(value);
}

async function loadMenus() {
    isLoading.value = true;
    const user = getUserDetail();
    if (!user) { authService.logout(); return; }
    
    if (!canAccessPage.value) { isLoading.value = false; return; }

    try {
        menus.value = await apiService.get('/menus-predeterminados');
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', 'No se pudieron cargar los menús.', 'error');
    }
}

async function showMenuDetail(menu) {
    const itemsList = menu.items.map(item =>
        `<li class="list-group-item d-flex justify-content-between align-items-center border-0 px-0">
            <span><i class="fas fa-utensils text-muted me-2"></i>${item.alimento?.nombre || 'Item'}</span>
            <span class="badge bg-light text-dark border">${item.cantidad}x</span>
        </li>`
    ).join("");

    const nutricion = menu.nutricion_total || {};
    const modalImage = menu.imagen_url || 'https://via.placeholder.com/400x250?text=Menu';

    Swal.fire({
        title: `<span class="text-primary-nb">${menu.nombre}</span>`,
        html: `
            <div class="text-center mb-3">
                <img src="${modalImage}" class="rounded-4 shadow-sm w-100" style="height: 200px; object-fit: cover;">
            </div>
            <p class="text-muted small fst-italic">"${menu.descripcion || 'Sin descripción.'}"</p>
            <ul class="list-group list-group-flush mb-3 text-start">${itemsList}</ul>
            <div class="bg-light p-3 rounded-3 d-flex justify-content-between align-items-center">
                <div class="text-start lh-1">
                    <small class="d-block text-muted">Energía</small>
                    <strong>${(nutricion.calorias?.toFixed(0) || 0)} kcal</strong>
                </div>
                 <div class="text-end lh-1">
                    <small class="d-block text-muted">Precio</small>
                    <strong class="text-success fs-5">${formatCurrency(menu.costo_total || 0)}</strong>
                </div>
            </div>
        `,
        showCancelButton: true,
        confirmButtonText: 'Agregar a Lonchera',
        confirmButtonColor: '#4CAF50',
        cancelButtonText: 'Cerrar',
        customClass: { popup: 'rounded-4' }
    }).then((result) => {
        if (result.isConfirmed) addMenuToProfile(menu);
    });
}

async function addMenuToProfile(menuDetail) {
     if (!canAddMenu.value) {
         return Swal.fire('Plan Básico', 'Actualiza a Estándar para agregar menús predeterminados.', 'info');
     }
     
     // ... (Lógica de agregar menú igual que antes) ...
     // Para ahorrar espacio aquí, asumimos que reutilizamos la lógica de addMenuToProfile que ya tenías funcional.
     // Si la necesitas completa, avísame. Aquí simulo la llamada para conectar con tu lógica existente.
     // Copia aquí la función addMenuToProfile completa que te di en pasos anteriores.
     
     // --- INICIO COPIA RAPIDA DE LOGICA ANTERIOR ---
     let userHijos = [], userDirecciones = [];
     try {
        Swal.fire({ title: 'Cargando...', didOpen: () => Swal.showLoading() });
        const user = getUserDetail();
        [userHijos, userDirecciones] = await Promise.all([
            apiService.get('/children?usuario_id=' + user.id),
            apiService.get('/addresses?usuario_id=' + user.id)
        ]);
        Swal.close();
     } catch (error) { Swal.close(); return; }

     if (userHijos.length === 0) { Swal.fire('Alerta', 'Registra un hijo primero.', 'warning'); return; }

     let hijoSelectHtml = userHijos.length === 1 
        ? `<p class="mt-3 text-start alert alert-info p-2 small">Se asignará a: <strong>${userHijos[0].nombre}</strong></p>`
        : `<label class="form-label text-start w-100 mt-3 fw-bold small">1. ¿A cuál hijo?</label><select id="swal-hijo-select" class="form-select mb-2">${userHijos.map(h => `<option value="${h.id}">${h.nombre}</option>`).join("")}</select>`;
     
     let direccionSelectHtml = userDirecciones.length > 0
        ? `<label class="form-label text-start w-100 mt-2 fw-bold small">3. ¿Dónde entregar?</label><select id="swal-direccion-select" class="form-select"><option value="">-- Selecciona --</option>${userDirecciones.map(d => `<option value="${d.id}">${d.etiqueta} - ${d.direccion}</option>`).join("")}</select>`
        : `<p class="text-danger text-start small mt-3 p-2 bg-danger-subtle rounded">No tienes direcciones.</p>`;
     
    const { value: swalResult } = await Swal.fire({
        title: `Agregar: ${menuDetail.nombre}`,
        html: `${hijoSelectHtml}<label class="form-label text-start w-100 mt-2 fw-bold small">2. Fecha</label><input type="date" id="swal-fecha-select" class="form-control mb-2" value="${new Date().toISOString().split("T")[0]}" min="${new Date().toISOString().split("T")[0]}">${direccionSelectHtml}`,
        showCancelButton: true, confirmButtonColor: "#4CAF50", cancelButtonColor: "#6c757d", confirmButtonText: 'Confirmar',
        customClass: { popup: 'rounded-4' },
        preConfirm: () => {
            const hId = userHijos.length === 1 ? userHijos[0].id : document.getElementById('swal-hijo-select').value;
            const fecha = document.getElementById('swal-fecha-select').value;
            const dId = document.getElementById('swal-direccion-select')?.value;
            if (!fecha || !hId || !dId) { Swal.showValidationMessage("Todos los campos son obligatorios."); return false; }
            return { hijoId: parseInt(hId), fecha, direccionId: parseInt(dId) };
        }
    });

    if (!swalResult) return;

    try {
        Swal.fire({ title: 'Verificando restricciones...', didOpen: () => Swal.showLoading() });
        const restricciones = await apiService.getRestrictions(swalResult.hijoId);
        const warnings = [];

        menuDetail.items.forEach(item => {
            const foodName = item.alimento ? item.alimento.nombre : 'Desconocido';
            const foodId = item.alimento_id;
            const esAlergico = restricciones.some(r => r.tipo === 'alergia' && r.alimento_id === foodId);
            if (esAlergico) warnings.push(`<strong>ALERGIA DETECTADA:</strong> Contiene ${foodName}`);
            
            const prohibidos = restricciones.filter(r => r.tipo === 'prohibido' && r.texto);
            prohibidos.forEach(p => {
                if (foodName.toLowerCase().includes(p.texto.toLowerCase())) warnings.push(`<strong>Prohibido:</strong> ${foodName} contiene "${p.texto}"`);
            });
        });

        if (warnings.length > 0) {
             const confirm = await Swal.fire({
                title: '¡Riesgo de Salud!',
                html: `<div class="text-start alert alert-danger small">${warnings.join('<br>')}</div><p>¿Deseas continuar?</p>`,
                icon: 'warning',
                showCancelButton: true, confirmButtonColor: '#d33', confirmButtonText: 'Sí, acepto el riesgo'
            });
            if (!confirm.isConfirmed) return;
        }
    } catch (error) { console.error(error); }

    try {
         Swal.fire({ title: 'Agregando...', didOpen: () => Swal.showLoading() });
         const lb = await apiService.post('/lunchboxes', { hijo_id: swalResult.hijoId, fecha: swalResult.fecha, estado: "Borrador", direccion_id: swalResult.direccionId });
         for (const item of menuDetail.items) { await apiService.post('/lunchboxes/' + lb.id + '/items', { alimento_id: item.alimento_id, cantidad: item.cantidad }); }
         Swal.fire({ title: '¡Éxito!', text: 'Agregado a Mis Loncheras.', icon: 'success', timer: 1500, showConfirmButton: false });
         setTimeout(() => { router.push('/mis-loncheras'); }, 1500);
    } catch (error) { Swal.fire('Error', error.message, 'error'); }
}

onMounted(() => { loadMenus(); });
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light-subtle">
        
        <div class="d-flex justify-content-between align-items-end mb-5">
            <div>
                <h1 class="h3 fw-bold text-dark mb-1">Recetario NutriBox</h1>
                <p class="text-muted mb-0">Explora nuestras colecciones diseñadas por expertos.</p>
            </div>
            <div class="input-group shadow-sm rounded-pill overflow-hidden bg-white" style="width: 300px;">
                <span class="input-group-text bg-white border-0 ps-3"><i class="fas fa-search text-muted"></i></span>
                <input v-model="searchTerm" type="text" class="form-control border-0" placeholder="Buscar menú o sección...">
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
        </div>

        <div v-else class="menu-feed">
            
            <div v-for="(menus, sectionName) in menusBySection" :key="sectionName" class="section-block mb-5">
                <h5 class="fw-bold text-dark mb-3 ps-2 border-start border-4 border-success ps-3">{{ sectionName }}</h5>
                
                <div class="horizontal-scroll-wrapper pb-3 px-1">
                    <div class="d-flex gap-4">
                        <div v-for="menu in menus" :key="menu.id" class="menu-card-wrapper">
                            <div class="card h-100 border-0 shadow-sm rounded-4 overflow-hidden card-hover" @click="showMenuDetail(menu)">
                                <div class="position-relative" style="height: 160px;">
                                    <img :src="menu.imagen_url || 'https://via.placeholder.com/300x200'" class="w-100 h-100 object-fit-cover transition-scale">
                                    <div class="position-absolute bottom-0 start-0 w-100 p-3 bg-gradient-overlay text-white">
                                        <h6 class="fw-bold mb-0 text-truncate shadow-text">{{ menu.nombre }}</h6>
                                        <small class="opacity-75">{{ menu.items.length }} Ingredientes</small>
                                    </div>
                                    <div class="position-absolute top-0 end-0 m-2">
                                        <button class="btn btn-light btn-sm rounded-circle shadow-sm text-primary" @click.stop="addMenuToProfile(menu)">
                                            <i class="fas fa-plus"></i>
                                        </button>
                                    </div>
                                </div>
                                <div class="card-body p-3">
                                    <div class="d-flex justify-content-between align-items-center">
                                        <div class="text-muted small">
                                            <i class="fas fa-fire text-warning me-1"></i> {{ menu.nutricion_total?.calorias.toFixed(0) }}
                                        </div>
                                        <div class="fw-bold text-success small">
                                            {{ formatCurrency(menu.costo_total) }}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div v-if="Object.keys(menusBySection).length === 0" class="text-center py-5">
                <p class="text-muted">No se encontraron menús.</p>
            </div>

        </div>
    </main>
</template>

<style scoped>
.bg-light-subtle { background-color: #f8f9fa; }
.card-hover { cursor: pointer; transition: transform 0.3s ease; }
.card-hover:hover { transform: translateY(-5px); }
.card-hover:hover .transition-scale { transform: scale(1.05); }
.transition-scale { transition: transform 0.4s ease; }
.bg-gradient-overlay { background: linear-gradient(to top, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0) 100%); }
.shadow-text { text-shadow: 0 2px 4px rgba(0,0,0,0.5); }

/* SCROLL HORIZONTAL ESTILO NETFLIX */
.horizontal-scroll-wrapper {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scroll-behavior: smooth;
}
.horizontal-scroll-wrapper::-webkit-scrollbar { height: 6px; }
.horizontal-scroll-wrapper::-webkit-scrollbar-track { background: transparent; }
.horizontal-scroll-wrapper::-webkit-scrollbar-thumb { background: #e0e0e0; border-radius: 10px; }
.horizontal-scroll-wrapper::-webkit-scrollbar-thumb:hover { background: #bdbdbd; }

.menu-card-wrapper {
    min-width: 260px;
    width: 260px;
    flex-shrink: 0;
}

.section-block { animation: fadeInUp 0.5s ease-out; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
</style>
