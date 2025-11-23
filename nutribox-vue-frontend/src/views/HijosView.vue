<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import ChildCard from '@/components/ChildCard.vue';
import authService from '@/services/auth.service';
import { useRouter } from 'vue-router';

const router = useRouter(); 
const hijos = ref([]);
const userData = ref(null);
const isLoading = ref(true);
const searchTerm = ref('');

const filteredHijos = computed(() => {
    if (!searchTerm.value) return hijos.value;
    const lowerTerm = searchTerm.value.toLowerCase();
    return hijos.value.filter(h => h.nombre.toLowerCase().includes(lowerTerm));
});

const fetchHijos = async () => {
  isLoading.value = true;
  userData.value = getUserDetail();
  if (!userData.value) { authService.logout(); return; }
  
  try {
    const childrenList = await apiService.get('/children?usuario_id=' + userData.value.id);
    const childrenDetailsPromises = childrenList.map(hijo => apiService.get('/children/' + hijo.id + '/detail'));
    const detailedChildren = await Promise.all(childrenDetailsPromises);
    
    hijos.value = detailedChildren.map(detail => ({
        id: detail.id,
        nombre: detail.nombre,
        fecha_nacimiento: detail.fecha_nacimiento, 
        imagen_url: detail.imagen_url,
        restricciones_count: detail.restricciones.length,
        loncheras_activas: detail.loncheras_recientes.filter(l => l.estado !== 'Archivada').length,
        // Pasamos el dato de calorías a la tarjeta
        promedio_calorias: detail.estadisticas ? detail.estadisticas.promedio_calorias : 0
    }));
    
    isLoading.value = false;
  } catch (error) {
    isLoading.value = false;
    Swal.fire('Error', error.message || 'No se pudieron cargar los hijos.', 'error');
  }
};

const openChildModal = async (hijoToEdit = null) => {
    const isEdit = !!hijoToEdit;
    const title = isEdit ? "Editar Hijo" : "Agregar Nuevo Hijo";
    const btnText = isEdit ? "Actualizar" : "Guardar";
    
    const defaultNombre = hijoToEdit ? hijoToEdit.nombre : '';
    const defaultFecha = hijoToEdit ? (hijoToEdit.fecha_nacimiento || '') : '';
    const defaultImg = hijoToEdit ? (hijoToEdit.imagen_url || '') : '';

        // Obtener fecha de hoy para el límite máximo (YYYY-MM-DD)
    const today = new Date().toISOString().split("T")[0];

    const { value: formValues } = await Swal.fire({
        title: title,
        html: `
            <label class="form-label w-100 text-start fw-bold">Nombre</label>
            <input id="swal-nombre" class="form-control mb-3" placeholder="Nombre" value="${defaultNombre}">
            
            <label class="form-label w-100 text-start fw-bold">Fecha de Nacimiento</label>
            <input id="swal-fecha" type="date" class="form-control mb-3" value="${defaultFecha}" max="${today}">
            
            <label class="form-label w-100 text-start fw-bold">URL Foto (Opcional)</label>
            <input id="swal-img" class="form-control mb-3" placeholder="https://..." value="${defaultImg}">
        `,
        showCancelButton: true,
        confirmButtonColor: "#4CAF50",
        confirmButtonText: btnText,
        focusConfirm: false,
        preConfirm: () => {
            const nombre = document.getElementById("swal-nombre").value;
            const fecha = document.getElementById("swal-fecha").value;
            const img = document.getElementById("swal-img").value;
            
            if (!nombre || !fecha) {
                Swal.showValidationMessage("Nombre y Fecha son obligatorios.");
                return false;
            }

            // Validación fecha futura
            if (new Date(fecha) > new Date()) {
                Swal.showValidationMessage("🚫 La fecha no puede ser futura.");
                return false;
            }

            return { nombre, fecha_nacimiento: fecha, imagen_url: img || null };
        }
    });
    
    if (formValues) {
        try {
            Swal.showLoading();
            if (isEdit) {
                await apiService.updateChild(hijoToEdit.id, formValues);
                Swal.fire('Actualizado', 'Datos del hijo actualizados', 'success');
            } else {
                await apiService.createChild({ 
                    ...formValues,
                    usuario_id: userData.value.id
                });
                Swal.fire('Creado', 'Hijo agregado correctamente', 'success');
            }
            await fetchHijos(); 
        } catch (error) {
            Swal.fire('Error', error.message, 'error');
        }
    }
};

const deleteHijo = async (id) => {
    if ((await Swal.fire({ 
        title: "¿Eliminar perfil?", 
        text: "Se eliminará toda la información y loncheras asociadas.", 
        icon: 'warning', 
        showCancelButton: true, 
        confirmButtonColor: '#d33',
        confirmButtonText: 'Sí, eliminar',
        customClass: { popup: 'rounded-4' }
    })).isConfirmed) {
        try { await apiService.deleteChild(id); Swal.fire('Eliminado', 'El perfil ha sido borrado.', 'success'); await fetchHijos(); }
        catch (error) { Swal.fire('Error', error.message, 'error'); }
    }
};

const viewHijoDetail = async (id) => {
    router.push('/estadisticas'); 
};

onMounted(() => { fetchHijos(); });
</script>

<template>
  <main class="flex-grow-1 p-4 bg-light">
    <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-5 gap-3">
        <div>
            <h1 class="h3 fw-bold text-dark mb-1">Mis Hijos</h1>
            <p class="text-muted mb-0">Gestiona los perfiles de tus pequeños.</p>
        </div>
        <div class="d-flex gap-2">
            <div class="input-group card-shadow rounded-3 overflow-hidden bg-white" style="width: 250px;">
                <span class="input-group-text bg-white border-0 ps-3"><i class="fas fa-search text-muted"></i></span>
                <input type="text" class="form-control border-0" placeholder="Buscar..." v-model="searchTerm">
            </div>
            <button class="btn btn-success text-white px-4 rounded-3 shadow-sm fw-bold" @click="openChildModal(null)">
                <i class="fas fa-plus me-2"></i> Agregar Hijo
            </button>
        </div>
    </div>

    <div v-if="isLoading" class="text-center p-5"><div class="spinner-border text-primary-nb"></div></div>

    <div v-else-if="filteredHijos.length === 0" class="text-center p-5 bg-white rounded-4 card-shadow border border-dashed">
        <i class="fas fa-child fa-3x mb-3 text-muted opacity-50"></i>
        <h5 class="fw-bold text-dark">Aún no tienes hijos registrados</h5>
        <p class="text-muted small mb-3">Agrega un perfil para empezar a crear loncheras.</p>
        <button class="btn btn-outline-success rounded-pill px-4" @click="openChildModal(null)">Agregar Primero</button>
    </div>

    <div v-else class="row g-4">
      <div v-for="hijo in filteredHijos" :key="hijo.id" class="col-lg-4 col-md-6 col-xl-3">
        <ChildCard 
            :hijo="hijo" 
            @view-detail="viewHijoDetail" 
            @delete-hijo="deleteHijo"
            @edit-hijo="openChildModal(hijo)" 
        />
      </div>
    </div>
  </main>
</template>

<style scoped>
.card-shadow { box-shadow: 0 4px 15px rgba(0,0,0,0.05); }
.border-dashed { border-style: dashed !important; }
</style>

