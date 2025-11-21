<script setup>
import { ref, onMounted, watch } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail, hasRequiredMembership } from '@/utils/user';
import authService from '@/services/auth.service';
import RestrictionItem from '@/components/RestrictionItem.vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const userData = ref(null);
const hijos = ref([]);
const foods = ref([]);
const currentRestrictions = ref([]);
const isLoading = ref(true);
const selectedHijoId = ref(null);

const isPremium = hasRequiredMembership('Premium');

const loadInitialData = async () => {
    isLoading.value = true;
    userData.value = getUserDetail();
    if (!userData.value) { authService.logout(); return; }
    if (!isPremium) { isLoading.value = false; return; }

    try {
        const [childrenList, foodList] = await Promise.all([
            apiService.get('/children?usuario_id=' + userData.value.id),
            apiService.get('/foods?only_active=all')
        ]);
        hijos.value = childrenList;
        foods.value = foodList;
        const urlHijoId = router.currentRoute.value.query.hijoId;
        if (urlHijoId) selectedHijoId.value = parseInt(urlHijoId);
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message || 'No se pudieron cargar los datos.', 'error');
    }
};

const loadRestrictions = async () => {
    if (!selectedHijoId.value) { currentRestrictions.value = []; return; }
    try {
        // Swal.showLoading(); // Opcional: mostrar carga
        const rawRestrictions = await apiService.get('/restrictions?hijo_id=' + selectedHijoId.value);
        currentRestrictions.value = rawRestrictions.map(r => {
            let nombreAlimento = null;
            if (r.tipo === 'alergia' && r.alimento_id) {
                const food = foods.value.find(f => f.id === r.alimento_id);
                nombreAlimento = food ? food.nombre : 'Alimento Eliminado';
            }
            return { ...r, alimento_nombre: nombreAlimento };
        });
        // Swal.close();
    } catch (error) {
        // Swal.close();
        Swal.fire('Error', error.message || 'Error al cargar restricciones.', 'error');
    }
};

const showAddRestrictionModal = async () => {
    const foodOptions = foods.value.filter(f => f.activo).map(f => `<option value="${f.id}">${f.nombre}</option>`).join("");
    const swalHtml = `
        <label class="form-label fw-bold small">Tipo de Restricción</label>
        <select id="swal-tipo" class="form-select mb-3 rounded-3">
            <option value="alergia">⚠️ Alergia (Alimento específico)</option>
            <option value="prohibido">🚫 Prohibido (Contiene texto)</option>
        </select>
        <div id="alimento-field" class="mb-3">
            <label class="form-label fw-bold small">Selecciona el Alimento</label>
            <select id="swal-alimento" class="form-select rounded-3"><option value="">-- Buscar --</option>${foodOptions}</select>
        </div>
        <div id="texto-field" class="mb-3" style="display: none;">
            <label class="form-label fw-bold small">Texto a buscar (ej: "maní", "gluten")</label>
            <input id="swal-texto" class="form-control rounded-3" placeholder="Escribe aquí...">
        </div>`;

    const { value: formValues } = await Swal.fire({
        title: "Nueva Restricción",
        html: swalHtml,
        focusConfirm: false, showCancelButton: true,
        confirmButtonColor: "#4CAF50", cancelButtonColor: "#6c757d",
        confirmButtonText: "Guardar", cancelButtonText: "Cancelar",
        customClass: { popup: 'rounded-4' },
        preConfirm: () => {
            const tipo = document.getElementById("swal-tipo").value;
            const alimentoId = document.getElementById("swal-alimento").value;
            const texto = document.getElementById("swal-texto").value;
            if (tipo === "alergia" && !alimentoId) return Swal.showValidationMessage('Selecciona un alimento.');
            if (tipo === "prohibido" && !texto.trim()) return Swal.showValidationMessage('Ingresa el texto prohibido.');
            return { hijo_id: parseInt(selectedHijoId.value), tipo, alimento_id: tipo === "alergia" ? parseInt(alimentoId) : null, texto: tipo === "prohibido" ? texto.trim() : null };
        },
        didOpen: () => {
            const tipoSelect = document.getElementById("swal-tipo");
            const alimentoField = document.getElementById("alimento-field");
            const textoField = document.getElementById("texto-field");
            const toggleFields = () => {
                if (tipoSelect.value === "alergia") { alimentoField.style.display = "block"; textoField.style.display = "none"; }
                else { alimentoField.style.display = "none"; textoField.style.display = "block"; }
            };
            tipoSelect.addEventListener("change", toggleFields);
            toggleFields();
        }
    });
    
    if (formValues) {
        try {
            Swal.showLoading(); await apiService.post('/restrictions', formValues); Swal.close();
            Swal.fire({ icon: 'success', title: 'Guardado', toast: true, position: 'top-end', showConfirmButton: false, timer: 2000 });
            await loadRestrictions();
        } catch (error) { Swal.close(); Swal.fire('Error', error.message, 'error'); }
    }
};

const deleteRestriction = async (id) => {
    const result = await Swal.fire({
        title: "¿Eliminar restricción?", text: "Esta acción es permanente.", icon: 'warning',
        showCancelButton: true, confirmButtonColor: '#d33', cancelButtonColor: '#6c757d',
        confirmButtonText: 'Sí, eliminar', customClass: { popup: 'rounded-4' }
    });
    if (result.isConfirmed) {
        try {
            Swal.showLoading(); await apiService.delete('/restrictions/' + id); Swal.close();
            Swal.fire({ icon: 'success', title: 'Eliminada', toast: true, position: 'top-end', showConfirmButton: false, timer: 2000 });
            await loadRestrictions();
        } catch (error) { Swal.close(); Swal.fire('Error', error.message, 'error'); }
    }
};

watch(selectedHijoId, loadRestrictions);
onMounted(loadInitialData);
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="mb-5">
            <h1 class="h3 fw-bold text-dark mb-1">Restricciones Alimentarias</h1>
            <p class="text-muted mb-0">Gestiona las alergias y alimentos prohibidos para la seguridad de tus hijos.</p>
        </div>

        <div v-if="!isPremium" class="card p-5 text-center border-0 shadow-sm rounded-4">
            <i class="fas fa-lock text-warning mb-3" style="font-size: 48px;"></i>
            <h3 class="h4 fw-bold">Función Premium</h3>
            <p class="text-muted mb-0">Actualiza tu plan para gestionar restricciones avanzadas.</p>
        </div>

        <div v-else class="row g-4">
            <div class="col-lg-4">
                <div class="card border-0 shadow-sm rounded-4 h-100">
                    <div class="card-header bg-white border-bottom-0 pt-4 px-4">
                        <h6 class="fw-bold text-primary-nb mb-0"><i class="fas fa-user-cog me-2"></i>Configuración</h6>
                    </div>
                    <div class="card-body px-4 d-flex flex-column">
                        <p class="text-muted small mb-4">Selecciona un hijo para ver y gestionar sus restricciones de seguridad.</p>
                        <div class="mb-4">
                            <label class="form-label small fw-bold text-muted" for="hijoSelect">Hijo</label>
                            <select id="hijoSelect" class="form-select bg-light border-0 rounded-pill fw-medium py-2" v-model="selectedHijoId" :disabled="isLoading" style="cursor: pointer;">
                                <option :value="null">-- Selecciona un hijo --</option>
                                <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                            </select>
                        </div>
                        <div class="mt-auto">
                            <button 
                                class="btn btn-primary-nb w-100 rounded-pill py-2 fw-bold shadow-sm" 
                                @click="showAddRestrictionModal" 
                                :disabled="!selectedHijoId || isLoading"
                            >
                                <i class="fas fa-plus-circle me-2"></i> Agregar Restricción
                            </button>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-lg-8">
                <div class="card border-0 shadow-sm rounded-4 h-100">
                    <div class="card-header bg-white border-bottom-0 pt-4 px-4 d-flex justify-content-between align-items-center">
                        <h6 class="fw-bold text-dark mb-0">
                            <i class="fas fa-shield-alt me-2 text-primary-nb"></i>Restricciones Activas
                        </h6>
                        <span v-if="selectedHijoId" class="badge bg-light text-dark border rounded-pill px-3">
                            {{ currentRestrictions.length }} total
                        </span>
                    </div>
                    <div class="card-body px-4 p-3 bg-light-subtle overflow-auto" style="max-height: 600px;">
                        
                        <div v-if="isLoading" class="text-center py-5 text-muted">
                            <div class="spinner-border text-primary-nb mb-2" role="status"></div>
                            <p class="small mb-0">Cargando datos...</p>
                        </div>
                        <div v-else-if="!selectedHijoId" class="text-center py-5 text-muted border rounded-4 border-dashed bg-white mx-2 my-4">
                            <i class="fas fa-child fa-3x mb-3 opacity-25"></i>
                            <p class="fw-medium mb-0">Selecciona un hijo a la izquierda para comenzar.</p>
                        </div>
                        <div v-else-if="currentRestrictions.length === 0" class="text-center py-5 text-muted border rounded-4 border-dashed bg-white mx-2 my-4">
                            <i class="fas fa-check-circle fa-3x mb-3 opacity-25 text-success"></i>
                            <h6 class="fw-bold text-dark">¡Todo seguro!</h6>
                            <p class="small mb-0">No hay restricciones registradas para este hijo.</p>
                        </div>

                        <div v-else class="row g-3 pb-2">
                            <div class="col-12 col-md-6" v-for="r in currentRestrictions" :key="r.id">
                                <RestrictionItem 
                                    :restriction="r"
                                    @delete-restriction="deleteRestriction"
                                />
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.bg-primary-nb { background-color: #4CAF50 !important; }
.text-primary-nb { color: #4CAF50 !important; }
.btn-primary-nb { background-color: #4CAF50; border-color: #4CAF50; color: white; }
.btn-primary-nb:hover { background-color: #45a049; border-color: #45a049; transform: translateY(-1px); }
.bg-light-subtle { background-color: #f8f9fa !important; }
.border-dashed { border-style: dashed !important; }
/* Scrollbar personalizado */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #e0e0e0; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #ccc; }
</style>
