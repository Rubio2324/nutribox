<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';
import FoodItemCard from '@/components/FoodItemCard.vue';
import SelectedFoodItem from '@/components/SelectedFoodItem.vue';
import { useRouter, useRoute } from 'vue-router'; 

const isLoading = ref(true);
const userData = ref(null);
const foods = ref([]); 
const hijos = ref([]);
const direcciones = ref([]);
const selectedFoods = ref([]); 
const restricciones = ref([]); 

const selectedHijoId = ref(null);
const selectedDate = ref(new Date().toISOString().split("T")[0]); 
const selectedDireccionId = ref(null);
const searchTerm = ref(''); 
const filterCategory = ref(''); 

const router = useRouter();
const route = useRoute(); 

const CATEGORIAS = ["Granos", "Verduras", "Frutas", "Lácteos", "Proteínas", "Grasas", "Otros"];

function formatCurrency(value) {
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(value);
}

const loadInitialData = async () => {
    isLoading.value = true;
    userData.value = getUserDetail();
    if (!userData.value) { authService.logout(); return; }

    try {
        const [foodsList, childrenList, addressesList] = await Promise.all([
            apiService.get('/foods?only_active=true'), 
            apiService.get('/children?usuario_id=' + userData.value.id),
            apiService.get('/addresses?usuario_id=' + userData.value.id)
        ]);
        foods.value = foodsList;
        hijos.value = childrenList;
        direcciones.value = addressesList;

        const hijoIdFromUrl = route.query.hijoId;
        if (hijoIdFromUrl && hijos.value.some(h => h.id === parseInt(hijoIdFromUrl))) {
          selectedHijoId.value = parseInt(hijoIdFromUrl);
          await loadChildRestrictions();
        }
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message || 'No se pudieron cargar los datos iniciales.', 'error');
    }
};

const loadChildRestrictions = async () => {
    if (!selectedHijoId.value) { restricciones.value = []; return; }
    try { restricciones.value = await apiService.get('/restrictions?hijo_id=' + selectedHijoId.value); } 
    catch (error) { restrictions.value = []; }
};

watch(selectedHijoId, loadChildRestrictions);

const addFood = (foodId) => {
    const foodToAdd = foods.value.find(f => f.id === foodId);
    if (!foodToAdd) return;
    const existing = selectedFoods.value.find(f => f.id === foodId);
    if (existing) { existing.cantidad++; } else {
        selectedFoods.value.push({ ...foodToAdd, cantidad: 1 });
    }
};

const removeFood = (foodId) => { selectedFoods.value = selectedFoods.value.filter(f => f.id !== foodId); };
const updateQuantity = (foodId, newQuantity) => {
    const food = selectedFoods.value.find(f => f.id === foodId);
    if (food) { const quantity = parseInt(newQuantity); food.cantidad = !isNaN(quantity) && quantity >= 1 ? quantity : 1; }
};

const nutritionSummary = computed(() => {
    const summary = { totalCalorias: 0, totalProteinas: 0, totalCarbos: 0, totalCosto: 0, alertas: [] };
    selectedFoods.value.forEach(food => {
        summary.totalCalorias += food.kcal * food.cantidad;
        summary.totalProteinas += food.proteinas * food.cantidad;
        summary.totalCarbos += food.carbos * food.cantidad;
        summary.totalCosto += food.costo * food.cantidad;
    });

    if (selectedHijoId.value && restricciones.value.length > 0) {
        restricciones.value.filter(r => r.tipo === 'alergia').forEach(r => {
            if (selectedFoods.value.some(f => f.id === r.alimento_id)) {
                const alimentoAlergico = foods.value.find(f => f.id === r.alimento_id)?.nombre || "Alimento prohibido";
                summary.alertas.push({ type: 'danger', message: `ALERGIA CRÍTICA: Contiene ${alimentoAlergico}.` });
            }
        });
        const textosProhibidos = restricciones.value.filter(r => r.tipo === 'prohibido' && r.texto).map(r => r.texto.toLowerCase());
        selectedFoods.value.forEach(f => {
            if (textosProhibidos.some(t => f.nombre.toLowerCase().includes(t))) {
                 summary.alertas.push({ type: 'warning', message: `Advertencia: ${f.nombre} podría contener ${textosProhibidos.join(", ")}.` });
            }
        });
    }
    if (summary.totalCalorias > 500) summary.alertas.push({ type: 'info', message: 'Supera las 500 kcal recomendadas.' });
    else if (summary.totalCalorias < 200 && summary.totalCalorias > 0) summary.alertas.push({ type: 'info', message: 'Bajo contenido calórico (< 200 kcal).' });
    return summary;
});

const filteredFoods = computed(() => {
    let filtered = foods.value;
    if (searchTerm.value) {
        filtered = filtered.filter(f => f.nombre.toLowerCase().includes(searchTerm.value.toLowerCase()));
    }
    if (filterCategory.value) {
        filtered = filtered.filter(f => f.categoria === filterCategory.value);
    }
    return filtered;
});

// --- FUNCIÓN DE ARMADO RÁPIDO ---
const quickBuildLunchbox = async () => {
    if (!selectedHijoId.value) {
        Swal.fire('Atención', 'Selecciona un hijo primero para poder verificar sus restricciones.', 'warning');
        return;
    }

    const { value: budget } = await Swal.fire({
        title: 'Armado Rápido Inteligente',
        text: 'Ingresa tu presupuesto máximo para esta lonchera:',
        input: 'number',
        inputLabel: 'Presupuesto (COP)',
        inputPlaceholder: 'Ej: 15000',
        inputValue: 15000,
        showCancelButton: true,
        confirmButtonText: 'Recomendar',
        confirmButtonColor: '#FF9800',
        inputValidator: (value) => {
            if (!value || value <= 0) return 'Ingresa un valor válido mayor a 0';
        }
    });

    if (budget) {
        try {
            Swal.fire({ title: 'Buscando la mejor combinación...', didOpen: () => Swal.showLoading() });
            
            // Llamada a la API de recomendación
            const recommendedFoods = await apiService.recommendLunchbox(selectedHijoId.value, parseFloat(budget));
            
            // Limpiar selección actual y agregar recomendados
            selectedFoods.value = [];
            recommendedFoods.forEach(food => {
                selectedFoods.value.push({ ...food, cantidad: 1 });
            });
            
            Swal.close();
            Swal.fire({
                title: '¡Recomendación Lista!',
                text: `Hemos seleccionado ${recommendedFoods.length} alimentos balanceados dentro de tu presupuesto.`,
                icon: 'success',
                timer: 2000
            });

        } catch (error) {
            Swal.fire('Ups', error.message || 'No encontramos una combinación perfecta para ese presupuesto.', 'error');
        }
    }
};

const createLunchbox = async () => {
    if (!selectedHijoId.value || !selectedDate.value || selectedFoods.value.length === 0) { Swal.fire("Error", "Faltan datos.", "warning"); return; }
    const tieneAlergiaCritica = nutritionSummary.value.alertas.some(a => a.type === 'danger');
    if (tieneAlergiaCritica) {
        const result = await Swal.fire({ title: "¡ALERTA CRÍTICA!", text: "Contiene alérgenos. ¿Continuar?", icon: 'warning', showCancelButton: true, confirmButtonColor: '#4CAF50', cancelButtonColor: '#DC3545' });
        if (!result.isConfirmed) return;
    }
    try {
        Swal.fire({ title: 'Creando...', allowOutsideClick: false, didOpen: () => Swal.showLoading() });
        const newLunchbox = await apiService.post('/lunchboxes', { hijo_id: selectedHijoId.value, fecha: selectedDate.value, estado: "Borrador", direccion_id: selectedDireccionId.value ? parseInt(selectedDireccionId.value) : null });
        for (const food of selectedFoods.value) { await apiService.post(`/lunchboxes/${newLunchbox.id}/items`, { alimento_id: food.id, cantidad: food.cantidad }); }
        Swal.close(); Swal.fire('¡Éxito!', 'Lonchera creada.', 'success'); setTimeout(() => { router.push('/mis-loncheras'); }, 1500);
    } catch (error) { Swal.close(); Swal.fire('Error', error.message, 'error'); }
};

onMounted(() => { loadInitialData(); });
</script>

<template>
  <main class="flex-grow-1 p-4 bg-light">
    <div class="dashboard-header mb-4 d-flex justify-content-between align-items-center">
        <div>
            <h1 class="h3">Crear Nueva Lonchera</h1>
            <p class="text-muted mb-0">Selecciona los alimentos y asigna la entrega (Plan: {{ userData?.membresia?.tipo }})</p>
        </div>
        <button class="btn btn-warning shadow-sm text-dark fw-bold" @click="quickBuildLunchbox">
            <i class="fas fa-magic me-2"></i> Armado Rápido
        </button>
    </div>

    <div v-if="isLoading" class="text-center p-5">
      <i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i>
      <p class="mt-2 text-muted">Cargando datos...</p>
    </div>

    <div v-else class="row g-4">
      <div class="col-lg-6">
          <div class="card p-4 card-shadow mb-4">
              <h5 class="fw-bold mb-3">Información de la Lonchera</h5>
              <form id="lunchboxForm">
                  <div class="mb-3">
                      <label class="form-label">Hijo</label>
                      <select id="hijoSelect" class="form-select" required v-model="selectedHijoId">
                          <option :value="null" disabled>Selecciona un hijo</option>
                          <option v-for="hijo in hijos" :key="hijo.id" :value="hijo.id">{{ hijo.nombre }}</option>
                      </select>
                  </div>
                  <div class="mb-3">
                      <label class="form-label">Fecha</label>
                      <input type="date" id="fechaInput" class="form-control" required v-model="selectedDate" :min="new Date().toISOString().split('T')[0]">
                  </div>
                  <div class="mb-3">
                      <label class="form-label">Dirección de Entrega</label>
                      <select id="direccionSelect" class="form-select" v-model="selectedDireccionId">
                          <option :value="null">Selecciona una dirección (opcional)</option>
                          <option v-for="dir in direcciones" :key="dir.id" :value="dir.id">{{ dir.etiqueta }} - {{ dir.direccion }}</option>
                      </select>
                  </div>
              </form>
          </div>

          <div class="card p-4 card-shadow">
              <div class="d-flex justify-content-between align-items-center mb-3">
                  <h5 class="fw-bold mb-0">Catálogo ({{ filteredFoods.length }})</h5>
              </div>
              
              <div class="row g-2 mb-3">
                  <div class="col-md-7">
                      <input type="text" class="form-control" placeholder="Buscar alimento..." v-model="searchTerm">
                  </div>
                  <div class="col-md-5">
                      <select class="form-select" v-model="filterCategory">
                          <option value="">Todas</option>
                          <option v-for="cat in CATEGORIAS" :key="cat" :value="cat">{{ cat }}</option>
                      </select>
                  </div>
              </div>

              <div id="foodsContainer" style="max-height: 400px; overflow-y: auto;">
                  <p v-if="filteredFoods.length === 0" class="text-center text-muted">No se encontraron alimentos.</p>
                  <FoodItemCard
                      v-else
                      v-for="food in filteredFoods"
                      :key="food.id"
                      :food="food"
                      :formatCurrency="formatCurrency"
                      @add-food="addFood"
                  />
              </div>
          </div>
      </div>

      <div class="col-lg-6">
          <div class="card p-4 card-shadow mb-4">
              <h5 class="fw-bold mb-3">Alimentos Seleccionados ({{ selectedFoods.length }})</h5>
              <div id="selectedFoodsContainer" style="min-height: 150px; max-height: 400px; overflow-y: auto;">
                  <p v-if="selectedFoods.length === 0" class="text-center text-muted py-4">
                    <i class="fas fa-basket-shopping fa-2x mb-2 text-muted opacity-50 d-block"></i>
                    Selecciona alimentos del catálogo o usa el <strong class="text-warning cursor-pointer" @click="quickBuildLunchbox">Armado Rápido</strong>
                  </p>
                  <SelectedFoodItem
                      v-else
                      v-for="food in selectedFoods"
                      :key="food.id"
                      :food="food"
                      :formatCurrency="formatCurrency"
                      @update-quantity="updateQuantity"
                      @remove-food="removeFood"
                  />
              </div>
          </div>

          <div class="card p-4 card-shadow">
              <h5 class="fw-bold mb-3">Resumen Nutricional y Costos</h5>
              <div class="d-flex justify-content-between mb-2 border-bottom pb-2"><span>Calorías Totales:</span><strong id="totalCalorias">{{ nutritionSummary.totalCalorias.toFixed(1) }} kcal</strong></div>
              <div class="d-flex justify-content-between mb-2 border-bottom pb-2"><span>Proteínas Totales:</span><strong id="totalProteinas">{{ nutritionSummary.totalProteinas.toFixed(1) }} g</strong></div>
              <div class="d-flex justify-content-between mb-3 border-bottom pb-2"><span>Carbohidratos Totales:</span><strong id="totalCarbos">{{ nutritionSummary.totalCarbos.toFixed(1) }} g</strong></div>
               <div class="d-flex justify-content-between mb-4"><span class="fw-bold fs-5">Costo Total Estimado:</span><strong id="totalCosto" class="fs-5 text-danger">{{ formatCurrency(nutritionSummary.totalCosto) }}</strong></div>
              <div id="alertasRestriccion" class="mb-3">
                  <div v-for="(alerta, index) in nutritionSummary.alertas" :key="index" :class="['alert', `alert-${alerta.type}`, 'p-2', 'mb-2']" role="alert"><i :class="['fas', alerta.type === 'danger' || alerta.type === 'warning' ? 'fa-exclamation-triangle' : 'fa-info-circle', 'me-1']"></i>{{ alerta.message }}</div>
              </div>
              <button class="btn btn-primary-nb w-100 py-2" @click="createLunchbox" :disabled="selectedFoods.length === 0 || !selectedHijoId || !selectedDate"><i class="fas fa-check me-2"></i> Crear Lonchera</button>
          </div>
      </div>
    </div>
  </main>
</template>

<style scoped>
#foodsContainer::-webkit-scrollbar, #selectedFoodsContainer::-webkit-scrollbar { width: 6px; }
#foodsContainer::-webkit-scrollbar-thumb, #selectedFoodsContainer::-webkit-scrollbar-thumb { background-color: #ccc; border-radius: 3px; }
.cursor-pointer { cursor: pointer; }
</style>
