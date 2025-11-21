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
const statsData = ref(null); // Guardamos los datos puros aquí

const basicStats = ref({ avg_kcal: 0, avg_proteinas: 0, avg_carbos: 0 });

let chartInstances = []; 

// Función auxiliar de formato
function formatCurrency(value) {
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0 }).format(value);
}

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
  statsData.value = null; // Reset datos

  try {
    const stats = await apiService.get('/children/' + selectedHijoId.value + '/statistics');
    console.log("Estadísticas recibidas:", stats);

    if (!stats.consumo_diario || stats.consumo_diario.length === 0) {
        Swal.fire('Sin datos recientes', 'No hay loncheras CONFIRMADAS en los últimos 30 días.', 'info');
        isLoading.value = false;
        return;
    }

    statsData.value = stats; // Guardar datos para la tabla
    await nextTick(); 
    
    // Pequeño retardo para asegurar que el canvas existe en el DOM
    setTimeout(() => {
        renderCharts(stats);
    }, 100);

    isLoading.value = false;
  } catch (error) {
    isLoading.value = false;
    Swal.fire('Error', error.message || 'Error al cargar estadísticas', 'error');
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
    // Verificar si Chart.js está cargado
    if (typeof Chart === 'undefined') {
        console.error("Chart.js no está cargado. Revise index.html");
        Swal.fire("Error Técnico", "La librería de gráficos no cargó correctamente. Recarga la página.", "error");
        return;
    }

    // Limpiar gráficos anteriores
    chartInstances.forEach(chart => chart.destroy());
    chartInstances = [];

    const dates = stats.consumo_diario.map(d => d.fecha.slice(5)); // MM-DD

    // 1. TENDENCIA CALÓRICA
    const canvasCal = document.getElementById('chartCalories');
    if (canvasCal) {
        chartInstances.push(new Chart(canvasCal, {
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
                    pointRadius: 6,
                    pointBackgroundColor: '#4CAF50'
                }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        }));
    }

    // 2. MACROS
    const canvasMacro = document.getElementById('chartMacros');
    if (canvasMacro) {
        chartInstances.push(new Chart(canvasMacro, {
            type: 'doughnut',
            data: {
                labels: ['Proteínas', 'Carbohidratos'],
                datasets: [{
                    data: [stats.macro_porcentajes.proteinas_pct, stats.macro_porcentajes.carbos_pct],
                    backgroundColor: ['#2196F3', '#FF9800']
                }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        }));
    }

    // 3. COSTOS
    const canvasCost = document.getElementById('chartCost');
    if (canvasCost) {
        chartInstances.push(new Chart(canvasCost, {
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
            options: { responsive: true, maintainAspectRatio: false }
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
            
            <div v-else-if="selectedHijoId && statsData" class="row g-4">
                
                <div class="col-lg-8">
                    <div class="card p-4 card-shadow" style="height: 350px;">
                        <h5 class="fw-bold mb-3 text-success"><i class="fas fa-chart-line me-2"></i>Tendencia Calórica</h5>
                        <div style="position: relative; height: 100%; width: 100%;">
                            <canvas id="chartCalories"></canvas>
                        </div>
                    </div>
                </div>
                <div class="col-lg-4">
                    <div class="card p-4 card-shadow" style="height: 350px;">
                        <h5 class="fw-bold mb-3 text-primary-nb"><i class="fas fa-chart-pie me-2"></i>Macros</h5>
                        <div style="position: relative; height: 100%; width: 100%;">
                            <canvas id="chartMacros"></canvas>
                        </div>
                    </div>
                </div>
                <div class="col-12">
                    <div class="card p-4 card-shadow" style="height: 300px;">
                        <h5 class="fw-bold mb-3 text-warning text-dark"><i class="fas fa-coins me-2"></i>Historial de Gastos</h5>
                        <div style="position: relative; height: 100%; width: 100%;">
                            <canvas id="chartCost"></canvas>
                        </div>
                    </div>
                </div>

                <div class="col-12">
                    <div class="card p-4 card-shadow">
                        <h5 class="fw-bold mb-3">Detalle Diario</h5>
                        <div class="table-responsive">
                            <table class="table table-hover table-sm">
                                <thead class="table-light">
                                    <tr>
                                        <th>Fecha</th>
                                        <th>Calorías</th>
                                        <th>Proteínas</th>
                                        <th>Carbohidratos</th>
                                        <th>Costo</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr v-for="dia in statsData.consumo_diario" :key="dia.fecha">
                                        <td>{{ dia.fecha }}</td>
                                        <td>{{ dia.calorias }} kcal</td>
                                        <td>{{ dia.proteinas }} g</td>
                                        <td>{{ dia.carbos }} g</td>
                                        <td>{{ formatCurrency(dia.costo) }}</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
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
