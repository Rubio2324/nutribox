<script setup>
import { ref, onMounted, computed, watch, nextTick } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';
import { useRouter, useRoute } from 'vue-router'; 
import { getCalorieGoal } from '@/utils/nutrition';

// 1. PRIMERO DECLARAMOS EL ROUTER Y ROUTE (IMPORTANTE EL ORDEN)
const router = useRouter();
const route = useRoute(); 

// 2. LUEGO LAS VARIABLES REACTIVAS
const isLoading = ref(true);
const userData = ref(null);
const foods = ref([]); 
const hijos = ref([]);
const direcciones = ref([]);
const selectedFoods = ref([]); 
const restricciones = ref([]); 

const selectedHijoId = ref(null);
// Ahora sí podemos usar 'route' aquí porque ya fue declarado arriba
const selectedDate = ref(route.query.date || new Date().toISOString().split("T")[0]); 
const selectedDireccionId = ref(null);
const searchTerm = ref(''); 
const filterCategory = ref(''); 

let chartInstance = null; 

const CATEGORIAS = ["Granos", "Verduras", "Frutas", "Lácteos", "Proteínas", "Grasas", "Otros"];

function formatCurrency(value) {
    const num = Number(value);
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0 }).format(isNaN(num) ? 0 : num);
}

function getCategoryColor(cat) {
    const colors = {
        'Granos': 'bg-warning text-dark',
        'Verduras': 'bg-success text-white',
        'Frutas': 'bg-danger text-white',
        'Lácteos': 'bg-info text-dark',
        'Proteínas': 'bg-primary text-white',
        'Grasas': 'bg-secondary text-white',
        'Otros': 'bg-light text-dark border'
    };
    return colors[cat] || 'bg-light text-dark border';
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
        
        foods.value = foodsList.map(f => ({
            ...f,
            kcal: Number(f.kcal),
            proteinas: Number(f.proteinas),
            carbos: Number(f.carbos),
            costo: Number(f.costo),
            categoria: f.categoria || 'Otros' 
        }));

        hijos.value = childrenList;
        direcciones.value = addressesList;

        // Lógica para preseleccionar hijo desde URL
        const hijoIdFromUrl = route.query.hijoId;
        if (hijoIdFromUrl && hijos.value.some(h => h.id === parseInt(hijoIdFromUrl))) {
          selectedHijoId.value = parseInt(hijoIdFromUrl);
        }
        
        await nextTick();
        updateChart();
        
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message || 'No se pudieron cargar los datos iniciales.', 'error');
    }
};

const loadChildRestrictions = async () => {
    if (!selectedHijoId.value) { restricciones.value = []; return; }
    try { restricciones.value = await apiService.get('/restrictions?hijo_id=' + selectedHijoId.value); } 
    catch (error) { restricciones.value = []; }
};

watch(selectedHijoId, loadChildRestrictions);

const addFood = (foodId) => {
    const foodToAdd = foods.value.find(f => f.id === foodId);
    if (!foodToAdd) return;
    
    const existing = selectedFoods.value.find(f => f.id === foodId);
    if (existing) { 
        existing.cantidad++; 
    } else {
        selectedFoods.value.push({ 
            ...foodToAdd, 
            cantidad: 1,
            kcal: Number(foodToAdd.kcal),
            proteinas: Number(foodToAdd.proteinas),
            carbos: Number(foodToAdd.carbos),
            costo: Number(foodToAdd.costo)
        });
    }
    updateChart(); 
};

const removeFood = (foodId) => { 
    selectedFoods.value = selectedFoods.value.filter(f => f.id !== foodId);
    updateChart();
};

const updateQuantity = (foodId, change) => {
    const food = selectedFoods.value.find(f => f.id === foodId);
    if (food) { 
        const newQty = food.cantidad + change;
        if (newQty >= 1) {
            food.cantidad = newQty;
        } else {
            food.cantidad = 1; 
        }
        updateChart();
    }
};

// META DINÁMICA: Calcula calorías según edad
const metaCalorias = computed(() => {
    const hijo = hijos.value.find(h => h.id === selectedHijoId.value);
    return hijo && hijo.fecha_nacimiento ? getCalorieGoal(hijo.fecha_nacimiento) : 600;
});

const nutritionSummary = computed(() => {
    let totalCalorias = 0, totalProteinas = 0, totalCarbos = 0, totalCosto = 0;
    const alertas = [];

    selectedFoods.value.forEach(food => {
        const qty = food.cantidad || 1;
        totalCalorias += (food.kcal || 0) * qty;
        totalProteinas += (food.proteinas || 0) * qty;
        totalCarbos += (food.carbos || 0) * qty;
        totalCosto += (food.costo || 0) * qty;
    });

    if (selectedHijoId.value && restricciones.value.length > 0) {
        restricciones.value.filter(r => r.tipo === 'alergia').forEach(r => {
            if (selectedFoods.value.some(f => f.id === r.alimento_id)) {
                const alimentoAlergico = foods.value.find(f => f.id === r.alimento_id)?.nombre || "Alimento prohibido";
                alertas.push({ type: 'danger', message: `¡ALERGIA!: Contiene ${alimentoAlergico}.` });
            }
        });

        const prohibidos = restricciones.value.filter(r => r.tipo === 'prohibido' && r.texto);
        selectedFoods.value.forEach(food => {
            prohibidos.forEach(p => {
                if (food.nombre.toLowerCase().includes(p.texto.toLowerCase())) {
                    alertas.push({ type: 'warning', message: `Restricción: "${food.nombre}" contiene "${p.texto}".` });
                }
            });
        });
    }
    
    // ALERTA DE CALORÍAS (Con código unicode seguro para evitar errores)
    if (totalCalorias > metaCalorias.value) {
        alertas.push({ type: 'warning', message: `\u26A0 Excede la meta de ${metaCalorias.value} kcal recomendada.` });
    }
    
    return { totalCalorias, totalProteinas, totalCarbos, totalCosto, alertas };
});

const filteredFoods = computed(() => {
    let res = foods.value;
    if (searchTerm.value) {
        const term = searchTerm.value.toLowerCase();
        res = res.filter(f => f.nombre.toLowerCase().includes(term));
    }
    if (filterCategory.value && filterCategory.value !== "Todas") {
        res = res.filter(f => f.categoria === filterCategory.value);
    }
    return res;
});

const updateChart = () => {
    const ctx = document.getElementById('nutritionChart');
    if (!ctx) return;

    const kcal = nutritionSummary.value.totalCalorias;
    const meta = metaCalorias.value; // USAR META DINÁMICA
    const restante = Math.max(0, meta - kcal);

    const data = {
        labels: ['Calorías', 'Restante'],
        datasets: [{
            data: [kcal, restante],
            backgroundColor: ['#4CAF50', '#E0E0E0'],
            borderWidth: 0,
            hoverOffset: 4
        }]
    };

    if (chartInstance) {
        chartInstance.data = data;
        chartInstance.update();
    } else {
        chartInstance = new Chart(ctx, {
            type: 'doughnut',
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '75%',
                plugins: { legend: { display: false }, tooltip: { enabled: false } }
            }
        });
    }
};

watch(selectedFoods, () => { updateChart(); }, { deep: true });
watch(metaCalorias, () => { updateChart(); }); // Actualizar gráfico si cambia el niño

const quickBuildLunchbox = async () => {
    if (!selectedHijoId.value) { Swal.fire('Atención', 'Selecciona un hijo primero.', 'warning'); return; }
    const { value: budget } = await Swal.fire({ title: 'Armado Rápido', input: 'number', inputValue: 15000, confirmButtonText: 'Generar', showCancelButton: true, confirmButtonColor: '#FF9800' });
    if (budget) {
        try {
            Swal.fire({ title: 'Generando...', didOpen: () => Swal.showLoading() });
            const rec = await apiService.recommendLunchbox(selectedHijoId.value, parseFloat(budget));
            selectedFoods.value = [];
            rec.forEach(f => addFood(f.id)); 
            Swal.close();
        } catch (e) { Swal.fire('Error', e.message, 'error'); }
    }
};

const createLunchbox = async () => {
    // VALIDACIÓN DE DIRECCIÓN OBLIGATORIA
    if (!selectedHijoId.value || !selectedDate.value || selectedFoods.value.length === 0 || !selectedDireccionId.value) { 
        Swal.fire("Faltan Datos", "Por favor selecciona: Hijo, Fecha, Alimentos y una Dirección de entrega.", "warning"); 
        return; 
    }
    
    const dangerAlerts = nutritionSummary.value.alertas.filter(a => a.type === 'danger');
    if (dangerAlerts.length > 0) {
        // Usamos guion simple para evitar problemas de encoding con viñetas
        const allergensList = dangerAlerts.map(a => `- ${a.message.replace('¡ALERGIA!: ', '')}`).join('<br>');
        const result = await Swal.fire({
            title: '¡PELIGRO DE ALERGIA!',
            html: `Esta lonchera contiene alimentos prohibidos para este hijo:<br><br><strong>${allergensList}</strong><br><br>Si decides continuar, es bajo tu <strong>absoluta responsabilidad</strong>. ¿Deseas proceder de todas formas?`,
            icon: 'warning',
            showCancelButton: true,
            confirmButtonColor: '#d33',
            cancelButtonColor: '#3085d6',
            confirmButtonText: 'Sí, acepto el riesgo',
            cancelButtonText: 'No, cancelar',
            focusCancel: true,
            customClass: { popup: 'rounded-4' }
        });
        if (!result.isConfirmed) return;
    }

    try {
        Swal.fire({ title: 'Guardando...', didOpen: () => Swal.showLoading() });
        const newLb = await apiService.post('/lunchboxes', { hijo_id: selectedHijoId.value, fecha: selectedDate.value, direccion_id: selectedDireccionId.value });
        for (const f of selectedFoods.value) { await apiService.addItemToLunchbox(newLb.id, { alimento_id: f.id, cantidad: f.cantidad }); }
        Swal.fire('¡Listo!', 'Lonchera creada.', 'success').then(() => router.push('/mis-loncheras'));
    } catch (e) { Swal.fire('Error', e.message, 'error'); }
};

onMounted(() => { loadInitialData(); });
</script>

<template>
  <main class="flex-grow-1 p-4 bg-light">
    
    <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
            <h1 class="h3 fw-bold text-dark mb-0">Crear Lonchera</h1>
            <p class="text-muted mb-0 small">Diseña el menú perfecto para tu hijo.</p>
        </div>
        <button class="btn btn-warning shadow-sm fw-bold text-dark rounded-pill px-4" @click="quickBuildLunchbox">
            <i class="fas fa-bolt me-2"></i> Armado Rápido
        </button>
    </div>

    <div v-if="isLoading" class="text-center py-5"><div class="spinner-border text-primary-nb"></div></div>

    <div v-else class="row g-4">
        
        <div class="col-lg-3">
            <div class="card border-0 card-shadow h-100">
                <div class="card-header bg-white border-bottom-0 pt-4 px-4">
                    <h6 class="fw-bold text-primary-nb mb-0"><i class="fas fa-cog me-2"></i>Configuración</h6>
                </div>
                <div class="card-body px-4">
                    <div class="mb-3">
                        <label class="form-label small fw-bold text-muted">Hijo</label>
                        <select class="form-select bg-light border-0" v-model="selectedHijoId">
                            <option :value="null">Selecciona...</option>
                            <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                        </select>
                    </div>
                    <div class="mb-3">
                        <label class="form-label small fw-bold text-muted">Fecha de Entrega</label>
                        <input type="date" class="form-control bg-light border-0" v-model="selectedDate" :min="new Date().toISOString().split('T')[0]">
                    </div>
                    <div class="mb-4">
                        <label class="form-label small fw-bold text-muted">Dirección (Requerido)</label>
                        <select class="form-select bg-light border-0" v-model="selectedDireccionId">
                            <option :value="null" disabled>-- Selecciona una dirección --</option>
                            <option v-for="d in direcciones" :key="d.id" :value="d.id">{{ d.etiqueta }}</option>
                        </select>
                    </div>
                    
                    <hr class="text-muted opacity-25">
                    
                    <h6 class="fw-bold small text-muted mb-3">En la lonchera ({{ selectedFoods.length }})</h6>
                    <div class="selected-list overflow-auto pe-1" style="max-height: 300px;">
                        <div v-if="selectedFoods.length === 0" class="text-center text-muted small py-3 border rounded border-dashed">
                            <i class="fas fa-basket-shopping mb-1"></i><br>Cesta vacía
                        </div>
                        <div v-for="item in selectedFoods" :key="item.id" class="d-flex justify-content-between align-items-center mb-2 p-2 bg-light rounded">
                            <div class="text-truncate me-2 small" style="max-width: 100px;">
                                <span class="fw-bold d-block text-truncate">{{ item.nombre }}</span>
                                <span class="text-muted" style="font-size: 0.7rem;">{{ formatCurrency(item.costo * item.cantidad) }}</span>
                            </div>
                            <div class="d-flex align-items-center gap-1 bg-white rounded border px-1">
                                <button class="btn btn-xs text-muted" @click="updateQuantity(item.id, -1)">-</button>
                                <span class="small fw-bold mx-1" style="min-width: 15px; text-align: center;">{{ item.cantidad }}</span>
                                <button class="btn btn-xs text-muted" @click="updateQuantity(item.id, 1)">+</button>
                            </div>
                            <button class="btn btn-xs text-danger ms-1" @click="removeFood(item.id)"><i class="fas fa-times"></i></button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="col-lg-6">
            <div class="card border-0 card-shadow h-100">
                <div class="card-body p-4">
                    <div class="d-flex gap-2 mb-4">
                        <div class="input-group shadow-sm rounded-pill overflow-hidden bg-light">
                            <span class="input-group-text bg-light border-0 ps-3"><i class="fas fa-search text-muted"></i></span>
                            <input type="text" class="form-control bg-light border-0" placeholder="Buscar alimento..." v-model="searchTerm">
                        </div>
                        <select class="form-select border-0 bg-light shadow-sm rounded-pill w-auto" v-model="filterCategory" style="cursor: pointer;">
                            <option value="">Todas</option>
                            <option v-for="cat in CATEGORIAS" :key="cat" :value="cat">{{ cat }}</option>
                        </select>
                    </div>

                    <div class="row row-cols-2 row-cols-md-3 g-3 overflow-auto pe-1" style="max-height: 650px;">
                        <div class="col" v-for="food in filteredFoods" :key="food.id">
                            <div class="card h-100 border-0 shadow-sm food-card" @click="addFood(food.id)">
                                <div class="position-relative">
                                    <div class="position-absolute top-0 start-0 m-2 z-1">
                                        <span :class="['badge', getCategoryColor(food.categoria), 'shadow-sm']" style="font-size: 0.65rem;">
                                            {{ food.categoria }}
                                        </span>
                                    </div>

                                    <img :src="food.imagen_url || 'https://via.placeholder.com/150?text=Comida'" class="card-img-top rounded-top-4" style="height: 110px; object-fit: cover;">
                                    <button class="btn btn-sm btn-light rounded-circle position-absolute bottom-0 end-0 m-2 shadow-sm text-primary fw-bold" 
                                            style="width: 32px; height: 32px; padding: 0;"
                                            @click.stop="addFood(food.id)">
                                        <i class="fas fa-plus"></i>
                                    </button>
                                </div>
                                <div class="card-body p-2 text-center">
                                    <h6 class="card-title small fw-bold text-truncate mb-1">{{ food.nombre }}</h6>
                                    <p class="card-text small text-muted mb-0">{{ food.kcal }} kcal</p>
                                    <p class="card-text small text-success fw-bold">{{ formatCurrency(food.costo) }}</p>
                                </div>
                            </div>
                        </div>
                        <div v-if="filteredFoods.length === 0" class="col-12 text-center py-5 text-muted">
                            No se encontraron alimentos.
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="col-lg-3">
            <div class="card border-0 card-shadow sticky-top" style="top: 20px;">
                <div class="card-header bg-white border-bottom-0 pt-4 px-4 text-center">
                    <h6 class="fw-bold text-dark mb-0">Resumen Nutricional</h6>
                </div>
                <div class="card-body px-4">
                    
                    <div class="position-relative mx-auto mb-3" style="height: 140px; width: 140px;">
                        <canvas id="nutritionChart"></canvas>
                        <div class="position-absolute top-50 start-50 translate-middle text-center">
                            <h4 class="fw-bold mb-0 text-success">{{ nutritionSummary.totalCalorias.toFixed(0) }}</h4>
                            <small class="text-muted" style="font-size: 0.7rem;">kcal</small>
                        </div>
                    </div>

                    <div class="row text-center mb-4 small">
                        <div class="col-6 border-end">
                            <span class="d-block text-muted">Proteína</span>
                            <span class="fw-bold text-primary">{{ nutritionSummary.totalProteinas.toFixed(1) }}g</span>
                        </div>
                        <div class="col-6">
                            <span class="d-block text-muted">Carbos</span>
                            <span class="fw-bold text-warning">{{ nutritionSummary.totalCarbos.toFixed(1) }}g</span>
                        </div>
                    </div>

                    <div class="mt-4 bg-light p-3 rounded-4">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <span class="text-muted small">Total Estimado</span>
                            <h4 class="fw-bold text-dark mb-0">{{ formatCurrency(nutritionSummary.totalCosto) }}</h4>
                        </div>
                        
                        <div v-if="nutritionSummary.alertas.length" class="mb-3">
                            <div v-for="(a, i) in nutritionSummary.alertas" :key="i" :class="['alert', `alert-${a.type}`, 'p-2', 'small', 'mb-1']">
                                <i class="fas fa-info-circle me-1"></i> {{ a.message }}
                            </div>
                        </div>

                        <button class="btn btn-primary-nb w-100 rounded-pill fw-bold py-2 shadow-sm" 
                                :disabled="selectedFoods.length === 0"
                                @click="createLunchbox">
                            Crear Lonchera
                        </button>
                    </div>
                </div>
            </div>
        </div>

    </div>
  </main>
</template>

<style scoped>
.card-shadow { box-shadow: 0 4px 20px rgba(0,0,0,0.05); border-radius: 16px; }
.food-card { cursor: pointer; transition: transform 0.2s; border-radius: 16px; background: #fff; }
.food-card:hover { transform: translateY(-3px); box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important; }
.btn-xs { padding: 0.1rem 0.4rem; font-size: 0.75rem; }
.border-dashed { border-style: dashed !important; }
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #e0e0e0; border-radius: 10px; }
</style>
