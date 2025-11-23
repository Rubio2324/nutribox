<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail, hasRequiredMembership } from '@/utils/user';
import authService from '@/services/auth.service';
import { useRouter } from 'vue-router';

const router = useRouter();
const menus = ref([]);
const userData = ref(null);
const isLoading = ref(true);

const canAccessPage = computed(() => hasRequiredMembership('Free')); 
const canAddMenu = computed(() => hasRequiredMembership('Estandar'));

function formatCurrency(value) {
    const numberValue = Number(value);
    if (isNaN(numberValue)) return '$ 0';
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0, maximumFractionDigits: 0 }).format(numberValue);
}

async function loadMenus() {
    isLoading.value = true;
    userData.value = getUserDetail();
    if (!userData.value) { authService.logout(); return; }
    
    if (!canAccessPage.value) { isLoading.value = false; return; }

    try {
        const detailedMenus = await apiService.get('/menus-predeterminados');
        menus.value = detailedMenus;
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message || 'No se pudieron cargar los menús predeterminados.', 'error');
    }
}

async function showMenuDetail(menu) {
    if (!menu) return;

    const itemsList = menu.items.map(item =>
        `<li class="list-group-item d-flex justify-content-between align-items-center border-0 px-0">
            <span><i class="fas fa-utensils text-muted me-2"></i>${item.alimento?.nombre || 'Item'}</span>
            <span class="badge bg-light text-dark border">${item.cantidad}x</span>
        </li>`
    ).join("");

    const nutricion = menu.nutricion_total || {};
    const costo = menu.costo_total || 0;
    const modalImage = menu.imagen_url || 'https://via.placeholder.com/150?text=Menu';

    Swal.fire({
        title: `<span class="text-primary-nb">${menu.nombre}</span>`,
        html: `
            <div class="text-center position-relative">
                <img src="${modalImage}" alt="${menu.nombre}" class="rounded-4 shadow-sm mb-3" style="width: 100%; height: 180px; object-fit: cover;">
            </div>
            <div class="text-start px-2">
                <p class="text-muted small mb-3">"${menu.descripcion || 'Sin descripción.'}"</p>
                <h6 class="fw-bold text-dark border-bottom pb-2 mb-2">Contenido Completo</h6>
                <ul class="list-group list-group-flush mb-3">${itemsList}</ul>
                <div class="bg-light p-3 rounded-3">
                    <div class="d-flex justify-content-between mb-1"><span>Calorías:</span> <strong class="text-danger">${(nutricion.calorias?.toFixed(0) || 0)} kcal</strong></div>
                    <div class="d-flex justify-content-between mb-1"><span>Proteínas:</span> <strong>${(nutricion.proteinas?.toFixed(1) || 0)} g</strong></div>
                    <div class="d-flex justify-content-between mb-1"><span>Carbohidratos:</span> <strong>${(nutricion.carbohidratos?.toFixed(1) || 0)} g</strong></div>
                    <div class="d-flex justify-content-between border-top pt-2 mt-2"><span class="fs-5 fw-bold">Costo Total:</span> <strong class="fs-5 text-success">${formatCurrency(costo)}</strong></div>
                </div>
            </div>
        `,
        width: 500,
        confirmButtonColor: "#4CAF50",
        confirmButtonText: 'Cerrar',
        customClass: { popup: 'rounded-4' }
    });
}

async function addMenuToProfile(menuDetail) {
     if (!canAddMenu.value) return;
     if (!menuDetail || !menuDetail.items || menuDetail.items.length === 0) { Swal.fire('Error', 'Menú inválido.', 'warning'); return; }
     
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

    // --- INICIO: VALIDACIÓN DE RESTRICCIONES MEJORADA ---
    try {
        Swal.fire({ title: 'Verificando restricciones...', didOpen: () => Swal.showLoading() });
        const restricciones = await apiService.getRestrictions(swalResult.hijoId);
        
        const criticalAlerts = []; // Alergias (Rojo)
        const warningAlerts = [];  // Prohibidos (Amarillo)

        menuDetail.items.forEach(item => {
            const foodName = item.alimento ? item.alimento.nombre : 'Desconocido';
            const foodId = item.alimento_id;

            // 1. Verificar Alergias (ID exacto)
            const esAlergico = restricciones.some(r => r.tipo === 'alergia' && r.alimento_id === foodId);
            if (esAlergico) {
                criticalAlerts.push(`<strong>ALERGIA DETECTADA:</strong> Contiene ${foodName}`);
            }

            // 2. Verificar Prohibidos (Texto)
            const prohibidos = restricciones.filter(r => r.tipo === 'prohibido' && r.texto);
            prohibidos.forEach(p => {
                if (foodName.toLowerCase().includes(p.texto.toLowerCase())) {
                    warningAlerts.push(`<strong>Prohibido:</strong> ${foodName} contiene "${p.texto}"`);
                }
            });
        });

        // Si hay alertas de cualquier tipo, detenemos y mostramos el modal
        if (criticalAlerts.length > 0 || warningAlerts.length > 0) {
            
            let htmlContent = '<div class="text-start small">';
            
            // Renderizar Alergias (Rojo)
            if (criticalAlerts.length > 0) {
                htmlContent += criticalAlerts.map(msg => 
                    `<div class="alert alert-danger mb-2 p-2 border-danger"><i class="fas fa-skull-crossbones me-2"></i>${msg}</div>`
                ).join('');
            }

            // Renderizar Prohibidos (Amarillo)
            if (warningAlerts.length > 0) {
                htmlContent += warningAlerts.map(msg => 
                    `<div class="alert alert-warning mb-2 p-2 text-dark border-warning"><i class="fas fa-ban me-2"></i>${msg}</div>`
                ).join('');
            }
            
            htmlContent += '<p class="mt-3 mb-0 fw-bold text-center">¿Deseas asignar este menú de todas formas?</p></div>';

            // Lógica de colores y títulos dinámica
            const isCritical = criticalAlerts.length > 0;
            const titleText = isCritical ? '¡Peligro de Salud!' : 'Atención: Restricciones';
            const iconType = isCritical ? 'error' : 'warning';
            const confirmBtnColor = isCritical ? '#d33' : '#f0ad4e';
            const confirmBtnText = isCritical ? 'Sí, acepto el riesgo' : 'Sí, continuar';

            const confirm = await Swal.fire({
                title: titleText,
                html: htmlContent,
                icon: iconType,
                showCancelButton: true,
                confirmButtonColor: confirmBtnColor,
                cancelButtonColor: '#6c757d',
                confirmButtonText: confirmBtnText,
                cancelButtonText: 'Cancelar',
                focusCancel: true,
                customClass: { popup: 'rounded-4' }
            });

            if (!confirm.isConfirmed) return;
        }
    } catch (error) {
        console.error(error);
        await Swal.fire('Advertencia', 'No se pudieron verificar las restricciones automáticamente. Revisa los ingredientes manualmente.', 'info');
    }
    // --- FIN VALIDACIÓN ---
     
    try {
         Swal.fire({ title: 'Agregando...', didOpen: () => Swal.showLoading() });
         const lb = await apiService.post('/lunchboxes', { hijo_id: swalResult.hijoId, fecha: swalResult.fecha, estado: "Borrador", direccion_id: swalResult.direccionId, es_predeterminada: false });
         for (const item of menuDetail.items) { await apiService.post('/lunchboxes/' + lb.id + '/items', { alimento_id: item.alimento_id, cantidad: item.cantidad }); }
         Swal.fire({ title: '¡Éxito!', text: 'Agregado a Mis Loncheras.', icon: 'success', timer: 1500, showConfirmButton: false });
         setTimeout(() => { router.push('/mis-loncheras'); }, 1500);
    } catch (error) { Swal.fire('Error', error.message, 'error'); }
}

onMounted(() => { loadMenus(); });
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light-subtle">
        <div class="dashboard-header mb-5">
            <h1 class="h3 fw-bold text-dark mb-1">Menús Recomendados</h1>
            <p class="text-muted mb-0">Combinaciones perfectas diseñadas por expertos.</p>
        </div>

        <div v-if="!canAccessPage" class="card p-5 text-center shadow-sm border-0 rounded-4">
            <i class="fas fa-lock text-warning mb-3" style="font-size: 48px;"></i>
            <h3 class="h4 fw-bold">Función Bloqueada</h3>
            <p class="text-muted">Esta función no está disponible para el Plan Gratuito.</p>
        </div>

        <div v-else-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
        </div>

        <div v-else-if="menus.length === 0" class="text-center p-5 bg-white rounded-4 shadow-sm border border-dashed">
             <i class="fas fa-book-open fa-3x text-muted opacity-50 mb-3"></i>
             <h5 class="fw-bold text-dark">Aún no hay menús</h5>
             <p class="text-muted small">Pronto añadiremos nuevas opciones.</p>
        </div>

        <div v-else id="menusContainer" class="row g-4">
            <div v-for="menu in menus" :key="menu.id" class="col-md-6 col-lg-4 col-xl-3">
                <div class="card h-100 border-0 shadow-sm card-hover overflow-hidden" style="border-radius: 20px;">
                    
                    <div class="position-relative bg-light" style="height: 160px;">
                        <img :src="menu.imagen_url || 'https://via.placeholder.com/300x200?text=Menu'" class="w-100 h-100 object-fit-cover transition-scale">
                        <div class="position-absolute bottom-0 start-0 w-100 p-3 bg-gradient-overlay text-white">
                            <h5 class="fw-bold mb-0 text-truncate shadow-text">{{ menu.nombre }}</h5>
                            <span class="badge bg-warning text-dark rounded-pill mt-1" style="font-size: 0.7rem;">
                                <i class="fas fa-star me-1"></i>Recomendado
                            </span>
                        </div>
                    </div>
                    
                    <div class="card-body p-3 pt-3 d-flex flex-column">
                         <div class="mb-3 flex-grow-1">
                            <p class="text-muted small fst-italic mb-2 text-truncate">{{ menu.descripcion }}</p>
                            <ul class="list-unstyled small mb-0">
                                <li v-for="item in menu.items.slice(0, 3)" :key="item.id" class="mb-1 d-flex align-items-center">
                                    <i class="fas fa-check-circle text-success me-2"></i>
                                    <span class="text-dark fw-medium text-truncate">{{ item.alimento?.nombre || 'Item' }}</span>
                                    <span class="text-muted ms-1" style="font-size: 0.75em;">x{{ item.cantidad }}</span>
                                </li>
                                <li v-if="menu.items.length > 3" class="text-muted ms-4 fst-italic" style="font-size: 0.8em;">
                                    ... y {{ menu.items.length - 3 }} más
                                </li>
                            </ul>
                         </div>

                        <div class="d-flex justify-content-between align-items-center border-top pt-3">
                            <div class="d-flex align-items-center text-muted small">
                                <i class="fas fa-fire me-1 text-danger"></i>
                                <span>{{ menu.nutricion_total?.calorias?.toFixed(0) || 0 }} kcal</span>
                            </div>
                            <span class="h5 fw-bold text-dark mb-0">{{ formatCurrency(menu.costo_total || 0) }}</span>
                        </div>
                    </div>
                        
                    <div class="card-footer bg-white border-0 p-3 pt-0">
                        <div class="d-grid gap-2 d-flex">
                            <button class="btn btn-light flex-grow-1 rounded-3 fw-medium text-primary" @click="showMenuDetail(menu)">
                                <i class="fas fa-eye me-1"></i> Ver
                            </button>
                        
                            <button 
                                :class="['btn', 'flex-grow-1', 'rounded-3', 'fw-medium', canAddMenu ? 'btn-success text-white shadow-sm-hover' : 'btn-secondary opacity-75']" 
                                @click="addMenuToProfile(menu)"
                                :disabled="!canAddMenu"
                            >
                                <i class="fas fa-plus me-1"></i> Agregar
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
.card-hover { transition: transform 0.3s ease, box-shadow 0.3s ease; }
.card-hover:hover { transform: translateY(-5px); box-shadow: 0 10px 25px rgba(0,0,0,0.08) !important; }
.card-hover:hover .transition-scale { transform: scale(1.05); }
.transition-scale { transition: transform 0.5s ease; }
.bg-gradient-overlay { background: linear-gradient(to top, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0) 100%); }
.shadow-text { text-shadow: 0 2px 4px rgba(0,0,0,0.5); }
.shadow-sm-hover:hover { box-shadow: 0 4px 10px rgba(76, 175, 80, 0.3) !important; }
.border-dashed { border-style: dashed !important; }
.object-fit-cover { object-fit: cover; }
:deep(.swal2-html-container) .form-label { text-align: left !important; width: 100% !important; margin-bottom: .25rem; }
</style>
