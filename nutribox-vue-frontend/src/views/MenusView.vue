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

    const ordered = {};
    const priority = ['Recomendados', 'Bogotano', 'Vegetariano', 'Altos en Proteína'];
    
    priority.forEach(key => {
        if (groups[key]) {
            ordered[key] = groups[key];
            delete groups[key];
        }
    });
    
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
        `<li class="list-group-item d-flex justify-content-between align-items-center border-0 px-0 py-2 bg-transparent">
            <span class="fw-medium text-secondary"><i class="fas fa-check-circle text-success me-2"></i>${item.alimento?.nombre || 'Item'}</span>
            <span class="badge bg-light text-dark border">${item.cantidad}x</span>
        </li>`
    ).join("");

    const nutricion = menu.nutricion_total || {};
    const modalImage = menu.imagen_url || 'https://via.placeholder.com/400x250?text=Menu';

    Swal.fire({
        title: `<h4 class="fw-bold text-dark mb-0">${menu.nombre}</h4>`,
        html: `
            <div class="text-center mb-4 position-relative">
                <img src="${modalImage}" class="rounded-4 shadow-lg w-100" style="height: 220px; object-fit: cover;">
                <div class="position-absolute bottom-0 end-0 m-3">
                     <span class="badge bg-dark text-warning shadow-sm px-3 py-2 rounded-pill fs-6 fw-bold border border-warning">${formatCurrency(menu.costo_total || 0)}</span>
                </div>
            </div>
            
            <p class="text-muted fst-italic px-2 mb-4">"${menu.descripcion || 'Sin descripción.'}"</p>
            
            <div class="row g-2 mb-4 text-center">
                <div class="col-4">
                    <div class="p-3 bg-danger-subtle rounded-4 border border-danger-subtle">
                        <small class="d-block text-danger text-uppercase fw-bold" style="font-size: 0.65rem;">Calorías</small>
                        <strong class="text-dark fs-5">${(nutricion.calorias?.toFixed(0) || 0)}</strong>
                    </div>
                </div>
                <div class="col-4">
                    <div class="p-3 bg-primary-subtle rounded-4 border border-primary-subtle">
                         <small class="d-block text-primary text-uppercase fw-bold" style="font-size: 0.65rem;">Proteína</small>
                        <strong class="text-dark fs-5">${(nutricion.proteinas?.toFixed(0) || 0)}g</strong>
                    </div>
                </div>
                <div class="col-4">
                    <div class="p-3 bg-warning-subtle rounded-4 border border-warning-subtle">
                         <small class="d-block text-warning-emphasis text-uppercase fw-bold" style="font-size: 0.65rem;">Carbos</small>
                        <strong class="text-dark fs-5">${(nutricion.carbohidratos?.toFixed(0) || 0)}g</strong>
                    </div>
                </div>
            </div>

            <div class="text-start bg-light p-3 rounded-4 border">
                <h6 class="fw-bold text-dark ms-1 mb-2">Ingredientes</h6>
                <ul class="list-group list-group-flush mb-0 bg-transparent">${itemsList}</ul>
            </div>
        `,
        showCancelButton: true,
        confirmButtonText: 'Agregar a Lonchera',
        confirmButtonColor: '#10b981', // Verde esmeralda moderno
        cancelButtonText: 'Cerrar',
        cancelButtonColor: '#9ca3af',
        width: 550,
        customClass: { popup: 'rounded-5 p-4' }
    }).then((result) => {
        if (result.isConfirmed) addMenuToProfile(menu);
    });
}

async function addMenuToProfile(menuDetail) {
     if (!canAddMenu.value) {
         return Swal.fire({ icon: 'info', title: 'Plan Básico', text: 'Actualiza a Estándar para agregar menús predeterminados.', confirmButtonColor: '#4CAF50'});
     }
     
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
        ? `<div class="p-3 bg-primary-subtle text-primary rounded-3 mb-3 border border-primary-subtle fw-medium"><i class="fas fa-child me-2"></i>${userHijos[0].nombre}</div>`
        : `<label class="form-label text-secondary small fw-bold w-100 text-start">¿Para quién es?</label><select id="swal-hijo-select" class="form-select form-select-lg mb-3 bg-light border-0">${userHijos.map(h => `<option value="${h.id}">${h.nombre}</option>`).join("")}</select>`;
     
     let direccionSelectHtml = userDirecciones.length > 0
        ? `<label class="form-label text-secondary small fw-bold w-100 text-start mt-3">¿Dónde entregar?</label><select id="swal-direccion-select" class="form-select bg-light border-0"><option value="">-- Selecciona --</option>${userDirecciones.map(d => `<option value="${d.id}">${d.etiqueta} - ${d.direccion}</option>`).join("")}</select>`
        : `<p class="text-danger text-start small mt-3 p-2 bg-danger-subtle rounded">No tienes direcciones.</p>`;
     
    const { value: swalResult } = await Swal.fire({
        title: `Agregar ${menuDetail.nombre}`,
        html: `${hijoSelectHtml}<label class="form-label text-secondary small fw-bold w-100 text-start">Fecha de entrega</label><input type="date" id="swal-fecha-select" class="form-control bg-light border-0 mb-2" value="${new Date().toISOString().split("T")[0]}" min="${new Date().toISOString().split("T")[0]}">${direccionSelectHtml}`,
        showCancelButton: true, confirmButtonColor: "#10b981", cancelButtonColor: "#9ca3af", confirmButtonText: 'Confirmar',
        customClass: { popup: 'rounded-5 p-4' },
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
            if (esAlergico) warnings.push(`<strong>ALERGIA:</strong> Contiene ${foodName}`);
            
            const prohibidos = restricciones.filter(r => r.tipo === 'prohibido' && r.texto);
            prohibidos.forEach(p => {
                if (foodName.toLowerCase().includes(p.texto.toLowerCase())) warnings.push(`<strong>Prohibido:</strong> ${foodName} contiene "${p.texto}"`);
            });
        });

        if (warnings.length > 0) {
             const confirm = await Swal.fire({
                title: '¡Cuidado!',
                html: `<div class="text-start alert alert-danger border-0 rounded-3 shadow-sm small">${warnings.map(w => `<div><i class="fas fa-exclamation-circle me-2"></i>${w}</div>`).join('')}</div><p class="mb-0 fw-bold">¿Deseas continuar?</p>`,
                icon: 'warning',
                showCancelButton: true, confirmButtonColor: '#d33', confirmButtonText: 'Sí, acepto el riesgo', cancelButtonText: 'Cancelar', customClass: { popup: 'rounded-5' }
            });
            if (!confirm.isConfirmed) return;
        }
    } catch (error) { console.error(error); }

    try {
         Swal.fire({ title: 'Agregando...', didOpen: () => Swal.showLoading() });
         const lb = await apiService.post('/lunchboxes', { hijo_id: swalResult.hijoId, fecha: swalResult.fecha, estado: "Borrador", direccion_id: swalResult.direccionId });
         for (const item of menuDetail.items) { await apiService.post('/lunchboxes/' + lb.id + '/items', { alimento_id: item.alimento_id, cantidad: item.cantidad }); }
         Swal.fire({ title: '¡Hecho!', text: 'Agregado a tus loncheras.', icon: 'success', timer: 1500, showConfirmButton: false, customClass: { popup: 'rounded-5' } });
         setTimeout(() => { router.push('/mis-loncheras'); }, 1500);
    } catch (error) { Swal.fire('Error', error.message, 'error'); }
}

onMounted(() => { loadMenus(); });
</script>

<template>
    <main class="flex-grow-1 p-4 bg-soft-gray">
        
        <div class="d-flex justify-content-between align-items-end mb-5">
            <div>
                <h1 class="h3 fw-bolder text-dark mb-1 ls-tight">Recetario <span class="text-gradient">NutriBox</span></h1>
                <p class="text-secondary mb-0">Colecciones exclusivas diseñadas por expertos.</p>
            </div>
            <div class="input-group shadow-sm rounded-pill overflow-hidden bg-white d-none d-md-flex border-0" style="width: 320px;">
                <span class="input-group-text bg-white border-0 ps-4 text-muted"><i class="fas fa-search"></i></span>
                <input v-model="searchTerm" type="text" class="form-control border-0 py-2" placeholder="Buscar tu menú ideal...">
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-success" role="status"></div>
        </div>

        <div v-else class="menu-feed">
            
            <div v-for="(menus, sectionName) in menusBySection" :key="sectionName" class="section-block mb-5 animate-slide-up">
                <div class="d-flex align-items-center mb-4">
                    <h5 class="fw-bold text-dark mb-0 me-3 d-flex align-items-center gap-2">
                        <div class="section-indicator"></div>
                        {{ sectionName }}
                    </h5>
                    <div class="flex-grow-1 border-bottom opacity-10"></div>
                    <button class="btn btn-link text-muted text-decoration-none small fw-bold hover-underline">Ver todos <i class="fas fa-chevron-right ms-1" style="font-size: 0.7rem;"></i></button>
                </div>
                
                <div class="horizontal-scroll-wrapper pb-4 px-1">
                    <div class="d-flex gap-4">
                        <div v-for="menu in menus" :key="menu.id" class="menu-card-wrapper">
                            
                            <div class="card h-100 border-0 shadow-premium rounded-4 overflow-hidden card-hover recipe-card" @click="showMenuDetail(menu)">
                                
                                <div class="position-relative card-img-container">
                                    <img :src="menu.imagen_url || 'https://via.placeholder.com/300x200'" class="w-100 h-100 object-fit-cover transition-img">
                                    
                                    <div class="position-absolute top-0 start-0 w-100 h-100 bg-gradient-dark-bottom"></div>

                                    <div v-if="menu.etiqueta" class="position-absolute top-0 start-0 m-3">
                                        <span class="badge bg-warning text-dark shadow-lg rounded-pill fw-bold px-3 py-2 border border-white">
                                            {{ menu.etiqueta }}
                                        </span>
                                    </div>

                                    <div class="position-absolute bottom-0 start-0 w-100 p-3 text-white z-1">
                                        <h6 class="fw-bold mb-1 text-truncate text-shadow fs-5">{{ menu.nombre }}</h6>
                                        <div class="d-flex align-items-center gap-2 mt-1">
                                            <span class="badge glass-badge-light rounded-pill px-2 py-1 fw-medium">
                                                {{ formatCurrency(menu.costo_total) }}
                                            </span>
                                        </div>
                                    </div>
                                </div>

                                <div class="card-body p-3 d-flex flex-column bg-white">
                                    
                                    <div class="mb-3 flex-grow-1">
                                        <ul class="list-unstyled small mb-0 d-flex flex-column gap-2">
                                            <li v-for="item in menu.items.slice(0, 2)" :key="item.id" class="d-flex align-items-center text-secondary">
                                                <div class="check-circle me-2">
                                                    <i class="fas fa-check fa-xs"></i>
                                                </div>
                                                <span class="text-truncate fw-medium text-dark">{{ item.alimento?.nombre }}</span>
                                            </li>
                                            <li v-if="menu.items.length > 2" class="text-muted ms-4 fst-italic" style="font-size: 0.75rem;">
                                                +{{ menu.items.length - 2 }} ingredientes más
                                            </li>
                                        </ul>
                                    </div>

                                    <div class="d-flex justify-content-between align-items-center pt-3 border-top border-light">
                                        <div class="d-flex align-items-center gap-1">
                                            <div class="fire-icon"><i class="fas fa-fire"></i></div>
                                            <span class="fw-bold text-dark small">{{ menu.nutricion_total?.calorias.toFixed(0) }}</span>
                                            <span class="text-muted small" style="font-size: 0.7rem;">kcal</span>
                                        </div>
                                        
                                        <button class="btn btn-add-soft rounded-circle" @click.stop="addMenuToProfile(menu)" title="Agregar">
                                            <i class="fas fa-plus"></i>
                                        </button>
                                    </div>
                                </div>
                            </div>
                            </div>
                    </div>
                </div>
            </div>

            <div v-if="Object.keys(menusBySection).length === 0" class="text-center py-5">
                <i class="fas fa-search fa-2x text-muted opacity-25 mb-3"></i>
                <p class="text-muted">No encontramos menús con esa búsqueda.</p>
            </div>

        </div>
    </main>
</template>

<style scoped>
.bg-soft-gray { background-color: #fcfcfc; }
.text-gradient { background: linear-gradient(90deg, #10b981, #3b82f6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.text-gradient-danger { background: linear-gradient(90deg, #ef4444, #f97316); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.ls-tight { letter-spacing: -0.5px; }

/* Section Styling */
.section-indicator { width: 4px; height: 20px; background: #10b981; border-radius: 4px; }
.hover-underline:hover { text-decoration: underline !important; }

/* Card Styling */
.recipe-card { 
    background: white;
    border-radius: 24px; /* Bordes más curvos */
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); /* Efecto rebote sutil */
}
.shadow-premium { box-shadow: 0 10px 30px -10px rgba(0,0,0,0.08); }

.recipe-card:hover { 
    transform: translateY(-10px); 
    box-shadow: 0 20px 40px -10px rgba(0,0,0,0.15); 
}

.card-img-container { height: 200px; overflow: hidden; border-radius: 24px 24px 0 0; }
.transition-img { transition: transform 0.7s ease; }
.recipe-card:hover .transition-img { transform: scale(1.1); }

/* Gradientes y Textos */
.bg-gradient-dark-bottom { background: linear-gradient(to top, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0.4) 40%, rgba(0,0,0,0) 100%); }
.text-shadow { text-shadow: 0 2px 8px rgba(0,0,0,0.6); }

/* Badges */
.glass-badge-light {
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(4px);
    color: #1f2937;
    border: 1px solid rgba(255, 255, 255, 0.5);
}

/* Ingredientes Check */
.check-circle {
    width: 18px; height: 18px;
    background-color: #ecfdf5; /* Verde muy claro */
    color: #10b981; /* Verde esmeralda */
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
}

/* Icono Fuego */
.fire-icon {
    color: #ef4444; /* Rojo */
    background-color: #fef2f2;
    width: 24px; height: 24px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.75rem;
    margin-right: 4px;
}

/* Botón Añadir Suave */
.btn-add-soft {
    width: 40px; height: 40px;
    display: flex; align-items: center; justify-content: center;
    background-color: #f3f4f6; 
    color: #374151;
    border: none;
    transition: all 0.3s ease;
}
.recipe-card:hover .btn-add-soft {
    background-color: #10b981;
    color: white;
    transform: scale(1.1) rotate(90deg); /* Rotación juguetona */
}

/* Scroll Horizontal */
.horizontal-scroll-wrapper {
    overflow-x: auto;
    padding-bottom: 2rem; /* Más espacio para la sombra */
    -webkit-overflow-scrolling: touch;
    scroll-behavior: smooth;
}
.horizontal-scroll-wrapper::-webkit-scrollbar { height: 0px; } 

.menu-card-wrapper {
    min-width: 290px;
    width: 290px;
    flex-shrink: 0;
}

.animate-slide-up { animation: slideUp 0.6s ease-out; }
@keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
</style>
