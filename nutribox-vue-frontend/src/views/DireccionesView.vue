<script setup>
import { ref, onMounted } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';

const addresses = ref([]);
const isLoading = ref(true);
const userData = ref(null);

// Función para elegir el ícono según la etiqueta
const getIconForLabel = (label) => {
    const lowerLabel = label.toLowerCase();
    if (lowerLabel.includes('casa') || lowerLabel.includes('hogar')) return 'fa-home';
    if (lowerLabel.includes('oficina') || lowerLabel.includes('trabajo')) return 'fa-building';
    if (lowerLabel.includes('colegio') || lowerLabel.includes('escuela') || lowerLabel.includes('jardin')) return 'fa-school';
    if (lowerLabel.includes('abuelos') || lowerLabel.includes('familiar')) return 'fa-user-friends';
    return 'fa-map-marker-alt';
};

const fetchAddresses = async () => {
    isLoading.value = true;
    userData.value = getUserDetail();
    if (!userData.value) { authService.logout(); return; }
    try {
        addresses.value = await apiService.getAddresses(userData.value.id);
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message || 'No se pudieron cargar las direcciones.', 'error');
    }
};

const openAddressModal = async (addressToEdit = null) => {
    const isEdit = !!addressToEdit;
    const title = isEdit ? "Editar Dirección" : "Nueva Dirección";
    const btnText = isEdit ? "Actualizar" : "Guardar";
    const defaultEtiqueta = addressToEdit ? addressToEdit.etiqueta : '';
    const defaultDireccion = addressToEdit ? addressToEdit.direccion : '';
    const defaultCiudad = addressToEdit ? addressToEdit.ciudad : '';

    const { value: formValues } = await Swal.fire({
        title: title,
        html: `
            <label class="form-label fw-bold small w-100 text-start">Etiqueta (ej: Casa, Colegio)</label>
            <input id="swal-etiqueta" class="form-control rounded-3 mb-3" placeholder="Nombre corto" value="${defaultEtiqueta}">
            <label class="form-label fw-bold small w-100 text-start">Dirección Completa</label>
            <input id="swal-direccion" class="form-control rounded-3 mb-3" placeholder="Calle/Cra..." value="${defaultDireccion}">
            <label class="form-label fw-bold small w-100 text-start">Ciudad</label>
            <input id="swal-ciudad" class="form-control rounded-3 mb-3" placeholder="Ciudad" value="${defaultCiudad}">
        `,
        focusConfirm: false, showCancelButton: true,
        confirmButtonColor: "#4CAF50", cancelButtonColor: "#6c757d",
        confirmButtonText: btnText, cancelButtonText: "Cancelar",
        customClass: { popup: 'rounded-4' },
        preConfirm: () => {
            const etiqueta = document.getElementById('swal-etiqueta').value.trim();
            const direccion = document.getElementById('swal-direccion').value.trim();
            const ciudad = document.getElementById('swal-ciudad').value.trim();
            if (!etiqueta || !direccion || !ciudad) return Swal.showValidationMessage("Todos los campos son obligatorios.");
            return { etiqueta, direccion, ciudad, usuario_id: userData.value.id };
        }
    });
    
    if (formValues) {
        try {
            Swal.showLoading();
            if (isEdit) { await apiService.updateAddress(addressToEdit.id, formValues); Swal.fire({ icon: 'success', title: 'Actualizada', toast: true, position: 'top-end', showConfirmButton: false, timer: 2000 }); }
            else { await apiService.createAddress(formValues); Swal.fire({ icon: 'success', title: 'Creada', toast: true, position: 'top-end', showConfirmButton: false, timer: 2000 }); }
            await fetchAddresses();
        } catch (error) { Swal.close(); Swal.fire('Error', error.message, 'error'); }
    }
};

const deleteAddress = async (id) => {
    const result = await Swal.fire({
        title: "¿Eliminar dirección?", text: "Esta acción no se puede deshacer.", icon: 'warning',
        showCancelButton: true, confirmButtonColor: '#d33', cancelButtonColor: '#6c757d',
        confirmButtonText: 'Sí, eliminar', customClass: { popup: 'rounded-4' }
    });
    if (result.isConfirmed) {
        try {
            Swal.showLoading(); await apiService.deleteAddress(id); Swal.close();
            Swal.fire({ icon: 'success', title: 'Eliminada', toast: true, position: 'top-end', showConfirmButton: false, timer: 2000 });
            await fetchAddresses();
        } catch (error) { Swal.close(); Swal.fire('Error', error.message, 'error'); }
    }
};

onMounted(fetchAddresses);
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-5 gap-3">
            <div>
                <h1 class="h3 fw-bold text-dark mb-1">Mis Direcciones</h1>
                <p class="text-muted mb-0">Administra tus lugares de entrega frecuentes.</p>
            </div>
            <button class="btn btn-primary-nb rounded-pill px-4 py-2 fw-bold shadow-sm" @click="openAddressModal(null)">
                <i class="fas fa-plus-circle me-2"></i> Agregar Nueva
            </button>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
        </div>

        <div v-else-if="addresses.length === 0" class="text-center p-5 bg-white rounded-4 shadow-sm border border-dashed">
            <i class="fas fa-map-marked-alt fa-3x text-muted opacity-50 mb-3"></i>
            <h5 class="fw-bold text-dark">Aún no tienes direcciones</h5>
            <p class="text-muted small mb-4">Agrega tu casa, oficina o el colegio de tus hijos para entregas más rápidas.</p>
            <button class="btn btn-outline-primary-nb rounded-pill px-4 fw-bold" @click="openAddressModal(null)">
                Agregar la Primera
            </button>
        </div>

        <div v-else class="row row-cols-1 row-cols-md-2 row-cols-xl-3 g-4">
            <div class="col" v-for="address in addresses" :key="address.id">
                <div class="card h-100 border-0 shadow-sm rounded-4 address-card overflow-hidden bg-white">
                    <div class="card-body p-4">
                        <div class="d-flex align-items-start mb-3">
                            <div class="icon-box bg-primary-subtle text-primary-nb rounded-circle d-flex align-items-center justify-content-center me-3 flex-shrink-0" style="width: 52px; height: 52px;">
                                <i :class="['fas', getIconForLabel(address.etiqueta), 'fs-4']"></i>
                            </div>
                            <div class="flex-grow-1 d-flex justify-content-between overflow-hidden">
                                <div class="pe-2">
                                    <h5 class="fw-bold text-dark mb-1 text-truncate" :title="address.etiqueta">{{ address.etiqueta }}</h5>
                                    <p class="text-muted small mb-0 fw-medium text-truncate"><i class="fas fa-city me-1 opacity-50"></i>{{ address.ciudad }}</p>
                                </div>
                                <div class="dropdown flex-shrink-0">
                                    <button class="btn btn-link text-muted p-1 no-arrow" type="button" data-bs-toggle="dropdown" aria-expanded="false">
                                        <i class="fas fa-ellipsis-v fa-lg p-2 rounded-circle bg-light-hover"></i>
                                    </button>
                                    <ul class="dropdown-menu dropdown-menu-end border-0 shadow rounded-3 p-1 font-small">
                                        <li><button class="dropdown-item py-2 rounded-2" @click="openAddressModal(address)"><i class="fas fa-pencil-alt me-2 text-primary"></i>Editar</button></li>
                                        <li><hr class="dropdown-divider my-1"></li>
                                        <li><button class="dropdown-item py-2 rounded-2 text-danger" @click="deleteAddress(address.id)"><i class="fas fa-trash-alt me-2"></i>Eliminar</button></li>
                                    </ul>
                                </div>
                            </div>
                        </div>
                        <p class="card-text text-secondary mb-0 pt-3 border-top" style="line-height: 1.5;">
                            <i class="fas fa-map-pin me-2 text-danger opacity-75"></i>
                            <span class="fw-medium">{{ address.direccion }}</span>
                        </p>
                    </div>
                    <div class="bg-primary-nb opacity-50" style="height: 4px;"></div>
                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.bg-primary-nb { background-color: #4CAF50 !important; }
.text-primary-nb { color: #4CAF50 !important; }
.bg-primary-subtle { background-color: #e8f5e9 !important; }
.btn-primary-nb { background-color: #4CAF50; border-color: #4CAF50; color: white; transition: all 0.2s; }
.btn-primary-nb:hover { background-color: #45a049; border-color: #45a049; transform: translateY(-2px); box-shadow: 0 4px 8px rgba(76, 175, 80, 0.2); }
.btn-outline-primary-nb { color: #4CAF50; border-color: #4CAF50; border-width: 2px; }
.btn-outline-primary-nb:hover { background-color: #4CAF50; color: white; }

.address-card { transition: transform 0.2s, box-shadow 0.2s; }
.address-card:hover { transform: translateY(-5px); box-shadow: 0 12px 24px rgba(0,0,0,0.08) !important; }
.border-dashed { border-style: dashed !important; }
.no-arrow::after { display: none !important; }
.bg-light-hover:hover { background-color: #f0f2f5; }
.dropdown-item:active { background-color: #e8f5e9; color: #212529; }
.font-small { font-size: 0.9rem; }
</style>
