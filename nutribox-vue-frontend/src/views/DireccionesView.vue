<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';

const addresses = ref([]);
const isLoading = ref(true);
const userData = ref(null);

// Limites y Estado
const maxDirecciones = computed(() => userData.value?.membresia?.max_direcciones || 0);
const currentCount = computed(() => addresses.value.length);
const canAddAddress = computed(() => maxDirecciones.value > 0 && currentCount.value < maxDirecciones.value);

// Iconos inteligentes
const getIconForLabel = (label) => {
    const l = label.toLowerCase();
    if (l.includes('casa') || l.includes('hogar')) return 'fa-home';
    if (l.includes('oficina') || l.includes('trabajo')) return 'fa-building';
    if (l.includes('colegio') || l.includes('escuela')) return 'fa-school';
    return 'fa-map-marker-alt';
};

const fetchAddresses = async () => {
    isLoading.value = true;
    userData.value = getUserDetail();
    if (!userData.value) { authService.logout(); return; }
    try {
        // Recargar detalle para asegurar membresía fresca
        const freshUserDetail = await apiService.get('/users/' + userData.value.id + '/detail');
        authService.saveUserDetail(freshUserDetail);
        userData.value = freshUserDetail;
        addresses.value = await apiService.getAddresses(userData.value.id);
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message, 'error');
    }
};

const openAddressModal = async (addr = null) => {
    if (!addr && !canAddAddress.value) return showLimitAlert();

    const isEdit = !!addr;
    const { value: form } = await Swal.fire({
        title: isEdit ? "Editar Dirección" : "Nueva Dirección",
        html: `
            <label class="form-label fw-bold small w-100 text-start">Etiqueta (Ej: Casa)</label>
            <input id="swal-etiqueta" class="form-control rounded-3 mb-3" value="${addr ? addr.etiqueta : ''}">
            <label class="form-label fw-bold small w-100 text-start">Dirección</label>
            <input id="swal-direccion" class="form-control rounded-3 mb-3" value="${addr ? addr.direccion : ''}">
            <label class="form-label fw-bold small w-100 text-start">Barrio / Ciudad</label>
            <div class="d-flex gap-2">
                <input id="swal-barrio" class="form-control rounded-3" placeholder="Barrio" value="${addr ? addr.barrio : ''}">
                <input id="swal-ciudad" class="form-control rounded-3" placeholder="Ciudad" value="${addr ? addr.ciudad : 'Bogotá'}">
            </div>
        `,
        focusConfirm: false, showCancelButton: true, confirmButtonColor: "#4CAF50", confirmButtonText: "Guardar",
        customClass: { popup: 'rounded-4' },
        preConfirm: () => {
            const etiqueta = document.getElementById('swal-etiqueta').value.trim();
            const direccion = document.getElementById('swal-direccion').value.trim();
            const barrio = document.getElementById('swal-barrio').value.trim();
            const ciudad = document.getElementById('swal-ciudad').value.trim();
            if (!etiqueta || !direccion) return Swal.showValidationMessage("Etiqueta y dirección obligatorias");
            return { etiqueta, direccion, barrio, ciudad, usuario_id: userData.value.id };
        }
    });
    
    if (form) {
        try {
            Swal.showLoading();
            if (isEdit) await apiService.updateAddress(addr.id, form);
            else await apiService.createAddress(form);
            Swal.close();
            Swal.fire({ icon: 'success', title: 'Guardado', toast: true, position: 'top-end', showConfirmButton: false, timer: 2000 });
            await fetchAddresses();
        } catch (e) { Swal.close(); Swal.fire('Error', e.message, 'error'); }
    }
};

const showLimitAlert = () => {
    if (maxDirecciones.value === 0) Swal.fire('Plan Básico', 'Tu plan actual no incluye direcciones guardadas.', 'info');
    else Swal.fire('Límite Alcanzado', `Tu plan ${userData.value.membresia.tipo} permite máximo ${maxDirecciones.value} direcciones.`, 'warning');
}

const deleteAddress = async (id) => {
    if ((await Swal.fire({ title: "¿Eliminar?", icon: 'warning', showCancelButton: true, confirmButtonColor: '#d33' })).isConfirmed) {
        await apiService.deleteAddress(id);
        fetchAddresses();
    }
};

onMounted(fetchAddresses);
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-5 gap-3">
            <div>
                <h1 class="h3 fw-bold text-dark mb-1">Mis Direcciones</h1>
                <p class="text-muted mb-0">
                    Administra tus lugares de entrega frecuentes.
                    <span class="badge bg-light text-dark border ms-2" v-if="userData">
                        Plan {{ userData.membresia.tipo }}
                    </span>
                </p>
            </div>
            
            <button 
                :class="['btn', 'rounded-pill', 'px-4', 'py-2', 'fw-bold', 'shadow-sm', canAddAddress ? 'btn-primary-nb' : 'btn-secondary']" 
                @click="openAddressModal(null)"
                :disabled="!canAddAddress && maxDirecciones > 0"
            >
                <i class="fas fa-plus-circle me-2"></i>
                <span v-if="maxDirecciones === 0">No disponible en Plan Básico</span>
                <span v-else-if="canAddAddress">Agregar ({{ currentCount }}/{{ maxDirecciones }})</span>
                <span v-else>Límite Alcanzado ({{ maxDirecciones }}/{{ maxDirecciones }})</span>
            </button>
        </div>

        <div v-if="isLoading" class="text-center p-5"><div class="spinner-border text-primary-nb"></div></div>

        <div v-else-if="addresses.length === 0" class="text-center p-5 bg-white rounded-4 shadow-sm border border-dashed">
            <i class="fas fa-map-marked-alt fa-3x text-muted opacity-50 mb-3"></i>
            <h5 class="fw-bold text-dark">Sin direcciones guardadas</h5>
            <p class="text-muted small mb-4">Agrega lugares frecuentes para agilizar tus pedidos.</p>
            <button v-if="canAddAddress" class="btn btn-outline-primary rounded-pill px-4" @click="openAddressModal(null)">Agregar Ahora</button>
        </div>

        <div v-else class="row row-cols-1 row-cols-md-2 row-cols-xl-3 g-4">
            <div class="col" v-for="address in addresses" :key="address.id">
                <div class="card h-100 border-0 shadow-sm rounded-4 address-card overflow-hidden bg-white">
                    <div class="card-body p-4 position-relative">
                        
                        <div class="position-absolute top-0 end-0 m-3 d-flex gap-1">
                            <button class="btn btn-sm btn-light text-primary rounded-circle shadow-sm" @click="openAddressModal(address)" title="Editar"><i class="fas fa-pencil-alt"></i></button>
                            <button class="btn btn-sm btn-light text-danger rounded-circle shadow-sm" @click="deleteAddress(address.id)" title="Eliminar"><i class="fas fa-trash-alt"></i></button>
                        </div>

                        <div class="d-flex align-items-center mb-3">
                            <div class="icon-box bg-primary-subtle text-primary-nb rounded-circle d-flex align-items-center justify-content-center me-3" style="width: 50px; height: 50px;">
                                <i :class="['fas', getIconForLabel(address.etiqueta), 'fs-4']"></i>
                            </div>
                            <div>
                                <h5 class="fw-bold text-dark mb-0">{{ address.etiqueta }}</h5>
                                <small class="text-muted">{{ address.ciudad }}</small>
                            </div>
                        </div>
                        
                        <div class="p-3 bg-light rounded-3">
                            <p class="mb-0 text-secondary fw-medium small" style="line-height: 1.4;">
                                <i class="fas fa-map-pin me-2 text-danger opacity-75"></i>
                                {{ address.direccion }}
                            </p>
                            <p v-if="address.barrio" class="mb-0 mt-1 text-muted small ms-4">
                                {{ address.barrio }}
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.address-card { transition: transform 0.2s, box-shadow 0.2s; }
.address-card:hover { transform: translateY(-5px); box-shadow: 0 10px 25px rgba(0,0,0,0.08) !important; }
.bg-primary-subtle { background-color: #e8f5e9 !important; }
.border-dashed { border-style: dashed !important; }
</style>
