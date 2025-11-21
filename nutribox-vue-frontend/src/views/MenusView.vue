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
        '<li class="list-group-item d-flex justify-content-between align-items-center">' +
            '<span>' + (item.alimento?.nombre || 'Alimento ' + item.alimento_id) + '</span>' +
            '<span class="badge bg-light text-dark">' + item.cantidad + 'x - ' + (item.alimento?.kcal * item.cantidad).toFixed(0) + ' kcal</span>' +
        '</li>'
    ).join("");

    const nutricion = menu.nutricion_total || {};
    const costo = menu.costo_total || 0;

    const swalHtml =
        '<div class="text-center">' +
            `<img src="${menu.imagen_url || 'https://via.placeholder.com/150'}" alt="${menu.nombre}" style="width: 150px; height: 150px; object-fit: cover; border-radius: 8px; margin-bottom: 1rem;">` +
        '</div>' +
        '<div class="text-start mt-3">' +
            '<p class="text-muted">' + (menu.descripcion || 'Descripción no disponible.') + '</p>' +
            '<h5 class="mt-4 mb-2 border-bottom pb-2">Alimentos Incluidos (' + menu.items.length + ')</h5>' +
            '<ul class="list-group list-group-flush">' + itemsList + '</ul>' +
            '<h5 class="mt-4 mb-2 border-bottom pb-2">Nutrición y Costo Total</h5>' +
            '<ul class="list-group list-group-flush">' +
                '<li class="list-group-item d-flex justify-content-between px-0">Calorías: <strong class="text-danger">' + (nutricion.calorias?.toFixed(1) || 0) + ' kcal</strong></li>' +
                '<li class="list-group-item d-flex justify-content-between px-0">Proteínas: <strong>' + (nutricion.proteinas?.toFixed(1) || 0) + ' g</strong></li>' +
                '<li class="list-group-item d-flex justify-content-between px-0">Carbohidratos: <strong>' + (nutricion.carbohidratos?.toFixed(1) || 0) + ' g</strong></li>' +
                '<li class="list-group-item d-flex justify-content-between px-0">Costo Total: <strong>' + formatCurrency(costo) + '</strong></li>' +
            '</ul>' +
        '</div>';

    Swal.fire({
        title: 'Detalle: ' + menu.nombre,
        html: swalHtml,
        width: 600,
        confirmButtonColor: "#4CAF50",
        confirmButtonText: 'Cerrar'
    });
}

async function addMenuToProfile(menuDetail) {
     if (!canAddMenu.value) {
         Swal.fire('Función Estándar', 'Necesitas un plan Estándar o Premium para agregar menús a tu perfil.', 'info');
         return;
     }
     if (!menuDetail || !menuDetail.items || menuDetail.items.length === 0) {
        Swal.fire('Error', 'El menú seleccionado está vacío o es inválido.', 'warning');
        return;
     }
     
     let userHijos = [];
     let userDirecciones = [];
     try {
        Swal.fire({ title: 'Cargando datos...', allowOutsideClick: false, didOpen: () => Swal.showLoading() });
        const user = getUserDetail();
        if (!user) { authService.logout(); return; }

        const [hijosList, direccionesList] = await Promise.all([
            apiService.get('/children?usuario_id=' + user.id),
            apiService.get('/addresses?usuario_id=' + user.id)
        ]);
        
        userHijos = hijosList;
        userDirecciones = direccionesList;
        Swal.close();
     } catch (error) {
        Swal.close();
        Swal.fire('Error', 'No se pudieron cargar tus datos. Intenta de nuevo.', 'error');
        return;
     }

     if (userHijos.length === 0) {
         Swal.fire('Advertencia', 'Debes tener al menos un hijo registrado para agregar un menú.', 'warning');
         router.push('/hijos');
         return;
     }

     let targetHijoId = null;
     let hijoSelectHtml = '';
     const today = new Date().toISOString().split("T")[0];

     if (userHijos.length === 1) {
        targetHijoId = userHijos[0].id;
        hijoSelectHtml = `<p class="mt-3 text-start">Se asignará a: <strong>${userHijos[0].nombre}</strong></p>`;
     } else {
        const hijoOptions = userHijos.map(h => `<option value="${h.id}">${h.nombre}</option>`).join("");
        hijoSelectHtml = 
            '<label for="swal-hijo-select" class="form-label text-start w-100 mt-3">1. ¿A cuál hijo?</label>' +
            '<select id="swal-hijo-select" class="form-select">' +
            hijoOptions +
            '</select>';
     }
     
     let direccionSelectHtml = '';
     if (userDirecciones.length > 0) {
        const direccionOptions = userDirecciones.map(d => `<option value="${d.id}">${d.etiqueta} - ${d.direccion}</option>`).join("");
        direccionSelectHtml = 
            '<label for="swal-direccion-select" class="form-label text-start w-100 mt-3">3. ¿Dónde entregar? (Obligatorio)</label>' +
            '<select id="swal-direccion-select" class="form-select">' +
            '<option value="">-- Selecciona una dirección --</option>' +
            direccionOptions +
            '</select>';
     } else {
         direccionSelectHtml = '<p class="text-danger text-start small mt-3"><i class="fas fa-exclamation-circle"></i> No tienes direcciones. Debes crear una en "Direcciones" para continuar.</p>';
     }
     
    const { value: swalResult } = await Swal.fire({
        title: `Agregar Menú: ${menuDetail.nombre}`,
        html: 
            hijoSelectHtml +
            '<label for="swal-fecha-select" class="form-label text-start w-100 mt-3">2. ¿Para qué fecha?</label>' +
            `<input type="date" id="swal-fecha-select" class="form-control" value="${today}" min="${today}">` +
            direccionSelectHtml,
        focusConfirm: false,
        showCancelButton: true,
        confirmButtonColor: "#4CAF50",
        cancelButtonColor: "#6c757d",
        confirmButtonText: 'Agregar',
        cancelButtonText: 'Cancelar',
        preConfirm: () => {
            const selectedHijoId = targetHijoId ? targetHijoId : parseInt(document.getElementById('swal-hijo-select').value);
            const selectedFecha = document.getElementById('swal-fecha-select').value;
            const dirSelect = document.getElementById('swal-direccion-select');
            const selectedDireccionId = dirSelect ? (dirSelect.value || null) : null;
            
            if (!selectedFecha) {
                Swal.showValidationMessage("Debes seleccionar una fecha."); return false;
            }
            if (!selectedHijoId) {
                Swal.showValidationMessage("Error al seleccionar el hijo."); return false;
            }
            // --- VALIDACIÓN DE DIRECCIÓN OBLIGATORIA ---
            if (!selectedDireccionId) {
                Swal.showValidationMessage("Es obligatorio seleccionar una dirección de entrega."); 
                return false;
            }
            
            return {
                hijoId: selectedHijoId,
                fecha: selectedFecha,
                direccionId: parseInt(selectedDireccionId)
            };
        }
    });

    if (!swalResult) {
        return;
    }
     
     if (swalResult.hijoId && swalResult.fecha) {
         try {
             Swal.fire({ title: 'Agregando menú...', allowOutsideClick: false, didOpen: () => Swal.showLoading() });
             
             const newLunchbox = await apiService.post('/lunchboxes', {
                 hijo_id: swalResult.hijoId,
                 fecha: swalResult.fecha,
                 estado: "Borrador",
                 direccion_id: swalResult.direccionId,
                 es_predeterminada: false 
             });
             
             for (const item of menuDetail.items) {
                 await apiService.post('/lunchboxes/' + newLunchbox.id + '/items', {
                     alimento_id: item.alimento_id, 
                     cantidad: item.cantidad
                 });
             }
             
             Swal.close();
             Swal.fire('¡Éxito!', 'Menú agregado a "Mis Loncheras" como Borrador.', 'success');
             setTimeout(() => { router.push('/mis-loncheras'); }, 1500);
         
         } catch (error) {
             Swal.close();
             Swal.fire('Error', error.message || 'Error al agregar el menú a tu perfil.', 'error');
         }
     }
}

onMounted(() => {
    loadMenus();
});

</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="dashboard-header mb-4">
            <h1 class="h3">Menús Predeterminados</h1>
            <p class="text-muted">Explora nuestras loncheras recomendadas y agrégalas a tu plan.</p>
        </div>

        <div v-if="!canAccessPage" class="card p-5 text-center card-shadow">
            <i class="fas fa-lock text-warning mb-3" style="font-size: 48px;"></i>
            <h3 class="h4">Función Bloqueada</h3>
            <p class="text-muted mb-4">Esta función no está disponible para tu plan actual.</p>
        </div>

        <div v-else-if="isLoading" class="text-center p-5">
            <i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i>
            <p class="mt-2 text-muted">Cargando menús...</p>
        </div>

        <div v-else-if="menus.length === 0" class="row g-4">
            <div class="col-12">
                <div class="card p-5 text-center card-shadow">
                    <i class="fas fa-info-circle text-muted mb-3 fs-1"></i>
                    <h4 class="h5">Aún no hay menús predeterminados</h4>
                    <p class="text-muted">Pronto añadiremos nuevas recomendaciones.</p>
                </div>
            </div>
        </div>

        <div v-else id="menusContainer" class="row g-4">
            <div v-for="menu in menus" :key="menu.id" class="col-md-4">
                <div class="card h-100 card-shadow">
                    <img 
                        :src="menu.imagen_url || 'https://via.placeholder.com/300x200?text=Menu'" 
                        class="card-img-top" 
                        :alt="menu.nombre"
                        style="height: 200px; object-fit: cover;">
                    
                    <div class="card-body d-flex flex-column">
                        <h5 class="card-title fw-bold">{{ menu.nombre }}</h5>
                        
                        <p class="card-text text-muted">{{ menu.descripcion }}</p>

                        <p class="card-text text-muted small">
                            {{ menu.items.length }} items |
                            {{ menu.nutricion_total?.calorias?.toFixed(0) || 0 }} kcal |
                            {{ formatCurrency(menu.costo_total || 0) }}
                        </p>
                        <ul class="list-unstyled mt-2 mb-3 small">
                           <li v-for="item in menu.items.slice(0, 3)" :key="item.alimento_id">
                                <i class="fas fa-check text-success me-1"></i>
                                {{ item.alimento?.nombre || `ID ${item.alimento_id}` }} ({{ item.cantidad }}x)
                           </li>
                           <li v-if="menu.items.length > 3" class="text-muted">... y más</li>
                        </ul>
                        
                        <div class="mt-auto d-grid gap-2">
                            <button 
                                class="btn btn-sm btn-outline-primary"
                                @click="showMenuDetail(menu)"
                            >
                                <i class="fas fa-eye me-1"></i> Ver Detalle (Receta)
                            </button>
                        
                            <button 
                                :class="['btn', 'btn-sm', canAddMenu ? 'btn-primary-nb' : 'btn-secondary']" 
                                @click="addMenuToProfile(menu)"
                                :disabled="!canAddMenu"
                                :title="canAddMenu ? 'Agregar a Mis Loncheras' : 'Requiere Plan Estándar o Premium'"
                            >
                                {{ canAddMenu ? 'Agregar a Mis Loncheras' : 'Requiere Estándar' }}
                            </button>
                        </div>
                        </div>
                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.card-body ul li { line-height: 1.4; }
:deep(.swal2-html-container) .form-label {
    text-align: left !important;
    width: 100% !important;
}
</style>
