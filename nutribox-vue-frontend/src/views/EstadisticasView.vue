<script setup>
import { ref, onMounted, watch, nextTick } from 'vue';
import { hasRequiredMembership, getUserDetail } from '@/utils/user';
import apiService from '@/services/api.service';
import Swal from 'sweetalert2';
import authService from '@/services/auth.service';
import { useRouter } from 'vue-router';

const router = useRouter();

const canViewAdvanced = hasRequiredMembership('Premium');
const canViewBasic = hasRequiredMembership('Estandar');

const hijos = ref([]);
const selectedHijoId = ref(null);
const isLoading = ref(false);
const isLoadingData = ref(false);
const statsData = ref(null); 

const basicStats = ref({ avg_kcal: 0, avg_proteinas: 0, avg_carbos: 0 });

let chartInstances = []; 

function formatCurrency(value) {
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0 }).format(value);
}

// --- CAMBIO DE SEGURIDAD ---
// Esta función ahora cierra la sesión antes de ir al home.
// Esto asegura que si el usuario da "Atrás" en el navegador, 
// el guardia de ruta lo mande al Login porque ya no tiene token.
const goToPlans = () => {
    authService.logout();
    router.push('/');
};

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
  statsData.value = null; 

  try {
    const stats = await apiService.get('/children/' + selectedHijoId.value + '/statistics');
    
    if (!stats.consumo_diario || stats.consumo_diario.length === 0) {
        Swal.fire('Sin datos', 'No hay loncheras confirmadas en los últimos 30 días.', 'info');
        isLoading.value = false;
        return;
    }

    statsData.value = stats; 
    await nextTick(); 
    
    setTimeout(() => {
        renderCharts(stats);
    }, 200);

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
                avg_kcal: freshDetail.resumen.avg_kcal || 0,
                avg_proteinas: freshDetail.resumen.avg_proteinas || 0,
                avg_carbos: freshDetail.resumen.avg_carbos || 0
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
    if (typeof Chart === 'undefined') return;

    chartInstances.forEach(chart => chart.destroy());
    chartInstances = [];

    const dates = stats.consumo_diario.map(d => d.fecha.slice(5));

    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'bottom',
                labels: { usePointStyle: true, padding: 20 }
            }
        }
    };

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
                    backgroundColor: (context) => {
                        const ctx = context.chart.ctx;
                        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
                        gradient.addColorStop(0, 'rgba(76, 175, 80, 0.5)');
                        gradient.addColorStop(1, 'rgba(76, 175, 80, 0.0)');
                        return gradient;
                    },
                    borderWidth: 3,
                    pointRadius: 6,
                    pointBackgroundColor: '#ffffff',
                    pointBorderColor: '#4CAF50',
                    pointBorderWidth: 2,
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    y: { beginAtZero: true, grid: { borderDash: [5, 5] } },
                    x: { grid: { display: false } }
                }
            }
        }));
    }

    const ctxMacro = document.getElementById('chartMacros')?.getContext('2d');
    if (ctxMacro) {
        chartInstances.push(new Chart(ctxMacro, {
            type: 'doughnut',
            data: {
                labels: ['Proteínas (g)', 'Carbohidratos (g)'],
                datasets: [{
                    data: [stats.macro_porcentajes.proteinas_pct, stats.macro_porcentajes.carbos_pct],
                    backgroundColor: ['#2196F3', '#FF9800'],
                    borderWidth: 0,
                    hoverOffset: 10
                }]
            },
            options: {
                ...commonOptions,
                cutout: '75%',
                plugins: {
                    legend: { position: 'bottom', labels: { usePointStyle: true, padding: 20 } }
                }
            }
        }));
    }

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
                    borderRadius: 6,
                    barThickness: 'flex',
                    maxBarThickness: 40
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    y: { beginAtZero: true, grid: { borderDash: [5, 5] } },
                    x: { grid: { display: false } }
                }
            }
        }));
    }
};
</script>

<template>
    <main class="flex-grow-1 bg-light"> 
        <div class="dashboard-header mb-4">
            <h1 class="h3">Estadísticas y Reportes</h1>
            <p class="text-muted">Monitorea la nutrición y el presupuesto.</p>
        </div>

        <div v-if="canViewAdvanced">
            <div class="card p-4 card-shadow mb-4 border-0">
                <h5 class="fw-bold mb-3">1. Selecciona un Hijo</h5>
                <select class="form-select form-select-lg" v-model="selectedHijoId" :disabled="isLoadingData">
                    <option :value="null">-- Selecciona --</option>
                    <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                </select>
            </div>

            <div v-if="isLoading" class="text-center py-5">
                <div class="spinner-border text-primary-nb" role="status">
                    <span class="visually-hidden">Cargando...</span>
                </div>
                <p class="mt-3 text-muted">Analizando datos nutricionales...</p>
            </div>
            
            <div v-else-if="selectedHijoId && statsData" class="row g-4">
                <div class="col-lg-8" style="min-width: 0;"> 
                    <div class="card border-0 card-shadow h-100">
                        <div class="card-header bg-white border-bottom-0 pt-4 ps-4">
                            <h5 class="fw-bold mb-0 text-success"><i class="fas fa-chart-line me-2"></i>Tendencia Calórica</h5>
                            <small class="text-muted">Evolución diaria de consumo</small>
                        </div>
                        <div class="card-body" style="height: 320px; position: relative;">
                            <canvas id="chartCalories"></canvas>
                        </div>
                    </div>
                </div>

                <div class="col-lg-4" style="min-width: 0;">
                    <div class="card border-0 card-shadow h-100">
                        <div class="card-header bg-white border-bottom-0 pt-4 ps-4">
                            <h5 class="fw-bold mb-0 text-primary-nb"><i class="fas fa-chart-pie me-2"></i>Macros</h5>
                            <small class="text-muted">Proteínas vs Carbohidratos</small>
                        </div>
                        <div class="card-body d-flex justify-content-center align-items-center" style="height: 320px; position: relative;">
                            <canvas id="chartMacros"></canvas>
                            <div class="position-absolute text-center" style="pointer-events: none;">
                                <h6 class="text-muted mb-0">Balance</h6>
                                <strong>%</strong>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="col-12" style="min-width: 0;">
                    <div class="card border-0 card-shadow">
                        <div class="card-header bg-white border-bottom-0 pt-4 ps-4">
                             <h5 class="fw-bold mb-0 text-warning text-dark"><i class="fas fa-coins me-2"></i>Historial de Gastos</h5>
                             <small class="text-muted">Inversión en loncheras por día</small>
                        </div>
                        <div class="card-body" style="height: 280px; position: relative;">
                            <canvas id="chartCost"></canvas>
                        </div>
                    </div>
                </div>

                <div class="col-12">
                    <div class="card border-0 card-shadow">
                        <div class="card-header bg-white border-bottom-0 pt-4 ps-4">
                            <h5 class="fw-bold mb-0">Detalle Diario</h5>
                        </div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table table-hover align-middle">
                                    <thead class="table-light">
                                        <tr>
                                            <th>Fecha</th>
                                            <th>Calorías</th>
                                            <th>Proteínas</th>
                                            <th>Carbohidratos</th>
                                            <th class="text-end">Costo</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="dia in statsData.consumo_diario" :key="dia.fecha">
                                            <td>{{ dia.fecha }}</td>
                                            <td>
                                                <div class="progress" style="height: 6px; width: 60px; margin-bottom: 4px;">
                                                    <div class="progress-bar bg-success" role="progressbar" :style="{width: Math.min(100, (dia.calorias/500)*100) + '%'}"></div>
                                                </div>
                                                {{ dia.calorias }} kcal
                                            </td>
                                            <td>{{ dia.proteinas }} g</td>
                                            <td>{{ dia.carbos }} g</td>
                                            <td class="text-end fw-bold">{{ formatCurrency(dia.costo) }}</td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div v-else class="text-center p-5 text-muted">
                <div class="mb-3 opacity-50">
                     <i class="fas fa-chart-area fa-4x"></i>
                </div>
                <h4>Selecciona un hijo para comenzar</h4>
                <p>Visualiza tendencias, control de gastos y balance nutricional.</p>
            </div>
        </div>
        
        <div v-else-if="canViewBasic" class="card p-5 text-center card-shadow border-0">
            <h3 class="fw-bold text-primary-nb mb-4">Estadísticas Básicas</h3>
            <p class="text-muted mb-4">Promedios globales basados en tus loncheras confirmadas:</p>
            
            <div class="row justify-content-center g-4 mb-5">
                <div class="col-md-3">
                    <div class="p-3 border rounded bg-light">
                        <h5 class="text-muted small text-uppercase">Calorías</h5>
                        <strong class="h2 text-success">{{ basicStats.avg_kcal }}</strong>
                        <span class="d-block text-muted small">kcal / lonchera</span>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="p-3 border rounded bg-light">
                        <h5 class="text-muted small text-uppercase">Proteínas</h5>
                        <strong class="h2 text-primary">{{ basicStats.avg_proteinas }}</strong>
                        <span class="d-block text-muted small">g / lonchera</span>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="p-3 border rounded bg-light">
                        <h5 class="text-muted small text-uppercase">Carbohidratos</h5>
                        <strong class="h2 text-warning">{{ basicStats.avg_carbos }}</strong>
                        <span class="d-block text-muted small">g / lonchera</span>
                    </div>
                </div>
            </div>

            <hr class="my-4 w-50 mx-auto">
            <p class="text-muted mb-4">¿Quieres ver gráficos detallados, historial por hijo y tendencias?</p>
            <button class="btn btn-warning btn-lg shadow-sm" @click="goToPlans">Función Premium</button>
        </div>
        
        <div v-else class="card p-5 text-center text-danger card-shadow border-0">
             <i class="fas fa-lock fa-3x mb-3"></i>
             <h4>Acceso Restringido</h4>
             <p>Actualiza tu plan para ver estadísticas.</p>
        </div>
    </main>
</template>

<style scoped>
.card-shadow {
    box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.05) !important;
    border-radius: 12px;
}
</style>
