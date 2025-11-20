<script setup>
import { ref, onMounted, watch, nextTick } from 'vue';
import { hasRequiredMembership, getUserDetail } from '@/utils/user';
import apiService from '@/services/api.service';
import Swal from 'sweetalert2';
import authService from '@/services/auth.service';

const canViewAdvanced = hasRequiredMembership('Premium');
const canViewBasic = hasRequiredMembership('Estandar');

const hijos = ref([]);
const selectedHijoId = ref(null);
const isLoading = ref(false);
const isLoadingData = ref(false);

const basicStats = ref({ avg_kcal: 0, avg_proteinas: 0, avg_carbos: 0 });

let chartInstances = []; 

async function loadHijos() {
  isLoadingData.value = true;
  const user = getUserDetail();
  if (!user) { authService.logout(); return; }
  try {
    hijos.value = await apiService.get('/children?usuario_id=' + user.id);
    isLoadingData.value = false;
  } catch (error) {
    isLoadingData.value = false;
  }
}

async function fetchAndRenderStats() {
  if (!selectedHijoId.value || !canViewAdvanced) return;
  isLoading.value = true;
  try {
    const stats = await apiService.get('/children/' + selectedHijoId.value + '/statistics');
    
    // Debug: Verificar si llegan datos
    console.log("Datos recibidos:", stats); 
    
    if (stats.consumo_diario.length === 0) {
        Swal.fire('Sin datos', 'No se encontraron loncheras confirmadas en los últimos 30 días.', 'info');
        isLoading.value = false;
        return;
    }

    await nextTick(); 
    renderCharts(stats);
    isLoading.value = false;
  } catch (error) {
    isLoading.value = false;
    Swal.fire('Error', error.message, 'error');
  }
}

async function loadBasicStats() {
    const user = getUserDetail();
    if (!user) return;
    try {
        const freshDetail = await apiService.get('/users/' + user.id + '/detail');
        if (freshDetail.resumen) {
            basicStats.value = {
                avg_kcal: freshDetail.resumen.avg_kcal,
                avg_proteinas: freshDetail.resumen.avg_proteinas,
                avg_carbos: freshDetail.resumen.avg_carbos
            };
        }
    } catch (e) {}
}

watch(selectedHijoId, fetchAndRenderStats);

onMounted(() => {
    if (canViewAdvanced) loadHijos();
    else if (canViewBasic) loadBasicStats();
});

const renderCharts = (stats) => {
    // Limpiar gráficos anteriores
    chartInstances.forEach(chart => chart.destroy());
    chartInstances = [];

    const dates = stats.consumo_diario.map(d => d.fecha.slice(5)); 

    // 1. TENDENCIA CALÓRICA
    const ctxCal = document.getElementById('chartCalories')?.getContext('2d');
    if (ctxCal) {
        chartInstances.push(new Chart(ctxCal, {
            type: 'line',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Calorías (kcal)',
                    data: stats.consumo_diario.map(d => d.calorias),
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.2)',
                    tension: 0.3,
                    fill: true,
                    pointRadius: 6, // <-- IMPORTANTE: Puntos grandes para que se vean si hay pocos datos
                    pointHoverRadius: 8
                }]
            },
            options: { responsive: true, plugins: { legend: { position: 'top' } } }
        }));
    }

    // 2. MACROS
    const ctxMacro = document.getElementById('chartMacros')?.getContext('2d');
    if (ctxMacro) {
        chartInstances.push(new Chart(ctxMacro, {
            type: 'doughnut',
            data: {
                labels: ['Proteínas', 'Carbohidratos'],
                datasets: [{
                    data: [stats.macro_porcentajes.proteinas_pct, stats.macro_porcentajes.carbos_pct],
                    backgroundColor: ['#2196F3', '#FF9800']
                }]
            }
        }));
    }

    // 3. COSTOS
    const ctxCost = document.getElementById('chartCost')?.getContext('2d');
    if (ctxCost) {
        chartInstances.push(new Chart(ctxCost, {
            type: 'bar',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Gasto Diario ($)',
                    data: stats.consumo_diario.map(d => d.costo),
                    backgroundColor: '#FFC107',
                    borderRadius: 4
                }]
            },
            options: { scales: { y: { beginAtZero: true } } }
        }));
    }
};
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="dashboard-header mb-4">
            <h1 class="h3">Estadísticas y Reportes</h1>
            <p class="text-muted">Monitorea la nutrición y el presupuesto.</p>
        </div>

        <div v-if="canViewAdvanced">
            <div class="card p-4 card-shadow mb-4">
                <h5 class="fw-bold">1. Selecciona un Hijo</h5>
                <select class="form-select" v-model="selectedHijoId" :disabled="isLoadingData">
                    <option :value="null">Selecciona un hijo</option>
                    <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                </select>
            </div>

            <div v-if="isLoading" class="text-center py-5"><i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i></div>
            
            <div v-else-if="selectedHijoId" class="row g-4">
                <div class="col-lg-8">
                    <div class="card p-4 card-shadow h-100">
                        <h5 class="fw-bold mb-3 text-success"><i class="fas fa-chart-line me-2"></i>Tendencia Calórica (30 días)</h5>
                        <canvas id="chartCalories" height="200"></canvas>
                    </div>
                </div>
                <div class="col-lg-4">
                    <div class="card p-4 card-shadow h-100">
                        <h5 class="fw-bold mb-3 text-primary-nb"><i class="fas fa-chart-pie me-2"></i>Balance de Macros</h5>
                        <canvas id="chartMacros" height="200"></canvas>
                    </div>
                </div>
                <div class="col-12">
                    <div class="card p-4 card-shadow">
                        <h5 class="fw-bold mb-3 text-warning text-dark"><i class="fas fa-coins me-2"></i>Historial de Gastos</h5>
                        <canvas id="chartCost" height="100"></canvas>
                    </div>
                </div>
            </div>

            <div v-else class="text-center p-5 text-muted">
                <i class="fas fa-chart-bar fa-3x mb-3"></i>
                <p>Selecciona un hijo para visualizar sus métricas avanzadas.</p>
            </div>
        </div>
        
        <div v-else-if="canViewBasic" class="card p-5 text-center card-shadow">
            <h3>Estadísticas Básicas</h3>
            <p>Promedio Global: {{ basicStats.avg_kcal }} kcal</p>
            <button class="btn btn-warning">Mejorar a Premium</button>
        </div>
        
        <div v-else class="card p-5 text-center text-danger">
             Acceso Restringido. Actualiza tu plan.
        </div>
    </main>
</template>
