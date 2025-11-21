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

// --- ESTILOS MEJORADOS PARA LOS GRÁFICOS ---
const renderCharts = (stats) => {
    if (typeof Chart === 'undefined') return;

    chartInstances.forEach(chart => chart.destroy());
    chartInstances = [];

    const dates = stats.consumo_diario.map(d => d.fecha.slice(5)); // Mostrar solo MM-DD

    // Configuración común para fuentes y estilo limpio
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.color = '#6c757d';
    
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'bottom',
                labels: { usePointStyle: true, padding: 20, boxWidth: 10 }
            },
            tooltip: {
                backgroundColor: 'rgba(33, 37, 41, 0.9)',
                padding: 12,
                cornerRadius: 8,
                titleFont: { size: 13 },
                bodyFont: { size: 13 },
                displayColors: false
            }
        },
        layout: { padding: { top: 10, bottom: 10, left: 10, right: 10 } }
    };

    // 1. Gráfico de Calorías (Línea con gradiente)
    const ctxCal = document.getElementById('chartCalories')?.getContext('2d');
    if (ctxCal) {
        const gradient = ctxCal.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, 'rgba(76, 175, 80, 0.25)');
        gradient.addColorStop(1, 'rgba(76, 175, 80, 0.0)');

        chartInstances.push(new Chart(ctxCal, {
            type: 'line',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Calorías (kcal)',
                    data: stats.consumo_diario.map(d => d.calorias),
                    borderColor: '#4CAF50',
                    backgroundColor: gradient,
                    borderWidth: 3,
                    pointBackgroundColor: '#ffffff',
                    pointBorderColor: '#4CAF50',
                    pointBorderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    tension: 0.4, // Curva suave
                    fill: true
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    y: { beginAtZero: true, grid: { borderDash: [4, 4], color: '#f0f0f0' }, border: { display: false } },
                    x: { grid: { display: false }, border: { display: false } }
                }
            }
        }));
    }

    // 2. Gráfico de Macros (Dona limpia)
    const ctxMacro = document.getElementById('chartMacros')?.getContext('2d');
    if (ctxMacro) {
        chartInstances.push(new Chart(ctxMacro, {
            type: 'doughnut',
            data: {
                labels: ['Proteínas (g)', 'Carbohidratos (g)'],
                datasets: [{
                    data: [stats.macro_porcentajes.proteinas_pct, stats.macro_porcentajes.carbos_pct],
                    backgroundColor: ['#3B82F6', '#F59E0B'], // Azul y Naranja modernos
                    borderWidth: 0,
                    hoverOffset: 5
                }]
            },
            options: {
                ...commonOptions,
                cutout: '75%', // Dona más delgada
                plugins: {
                    legend: { position: 'bottom', labels: { usePointStyle: true, padding: 20 } }
                }
            }
        }));
    }

    // 3. Gráfico de Costos (Barras redondeadas)
    const ctxCost = document.getElementById('chartCost')?.getContext('2d');
    if (ctxCost) {
        chartInstances.push(new Chart(ctxCost, {
            type: 'bar',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Inversión ($)',
                    data: stats.consumo_diario.map(d => d.costo),
                    backgroundColor: '#FFCA28',
                    borderRadius: 6,
                    barThickness: 16,
                    maxBarThickness: 30
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    y: { 
                        beginAtZero: true, 
                        grid: { borderDash: [4, 4], color: '#f0f0f0' }, 
                        border: { display: false },
                        ticks: { callback: (value) => '$' + value / 1000 + 'k' } 
                    },
                    x: { grid: { display: false }, border: { display: false } }
                }
            }
        }));
    }
};
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light-subtle"> 
        
        <div class="mb-5">
            <h1 class="h3 fw-bold text-dark mb-1">Monitor Nutricional</h1>
            <p class="text-muted mb-0">Análisis detallado de la alimentación y presupuesto.</p>
        </div>

        <div v-if="canViewAdvanced">
            
            <div class="card border-0 shadow-sm rounded-4 mb-4 overflow-hidden select-card">
                <div class="card-body p-4 d-flex align-items-center flex-wrap gap-3">
                    <div class="icon-box bg-success-subtle text-success rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width: 50px; height: 50px;">
                        <i class="fas fa-user-astronaut fs-4"></i>
                    </div>
                    <div class="flex-grow-1">
                        <label class="form-label small text-uppercase fw-bold text-secondary mb-1 ls-1">Analizando a:</label>
                        <select class="form-select form-select-lg border-0 bg-light fw-bold text-dark py-2" v-model="selectedHijoId" :disabled="isLoadingData" style="cursor: pointer;">
                            <option :value="null">Selecciona un perfil...</option>
                            <option v-for="h in hijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                        </select>
                    </div>
                    <div v-if="isLoading" class="text-muted small">
                        <div class="spinner-border spinner-border-sm text-success me-2"></div> Cargando datos...
                    </div>
                </div>
            </div>

            <div v-if="selectedHijoId && statsData" class="animate-fade-in">
                
                <div class="row g-4 mb-4">
                    <div class="col-lg-8"> 
                        <div class="card border-0 shadow-sm rounded-4 h-100 card-hover">
                            <div class="card-header bg-transparent border-0 pt-4 px-4 d-flex align-items-center">
                                <div class="me-3 rounded-2 bg-success" style="width: 4px; height: 24px;"></div>
                                <div>
                                    <h5 class="fw-bold mb-0 text-dark">Tendencia Calórica</h5>
                                    <small class="text-muted">Historial de consumo vs. días</small>
                                </div>
                            </div>
                            <div class="card-body px-4 pb-4" style="height: 350px; position: relative;">
                                <canvas id="chartCalories"></canvas>
                            </div>
                        </div>
                    </div>

                    <div class="col-lg-4">
                        <div class="card border-0 shadow-sm rounded-4 h-100 card-hover">
                            <div class="card-header bg-transparent border-0 pt-4 px-4 d-flex align-items-center">
                                <div class="me-3 rounded-2 bg-primary" style="width: 4px; height: 24px;"></div>
                                <div>
                                    <h5 class="fw-bold mb-0 text-dark">Balance de Macros</h5>
                                    <small class="text-muted">Proteína vs Carbohidratos</small>
                                </div>
                            </div>
                            <div class="card-body px-4 pb-4 d-flex justify-content-center align-items-center position-relative">
                                <div style="height: 250px; width: 100%;">
                                    <canvas id="chartMacros"></canvas>
                                </div>
                                <div class="position-absolute top-50 start-50 translate-middle text-center pointer-events-none">
                                    <span class="d-block text-muted small text-uppercase">Ratio</span>
                                    <h3 class="fw-bold text-dark mb-0">%</h3>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="row mb-4">
                    <div class="col-12">
                        <div class="card border-0 shadow-sm rounded-4 card-hover">
                            <div class="card-header bg-transparent border-0 pt-4 px-4 d-flex align-items-center">
                                <div class="me-3 rounded-2 bg-warning" style="width: 4px; height: 24px;"></div>
                                <div>
                                    <h5 class="fw-bold mb-0 text-dark">Inversión Diaria</h5>
                                    <small class="text-muted">Gasto estimado por lonchera</small>
                                </div>
                            </div>
                            <div class="card-body px-4 pb-4" style="height: 280px; position: relative;">
                                <canvas id="chartCost"></canvas>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="card border-0 shadow-sm rounded-4 card-hover">
                    <div class="card-header bg-transparent border-0 pt-4 px-4 mb-2">
                        <h5 class="fw-bold mb-0 text-dark">Desglose Diario</h5>
                    </div>
                    <div class="card-body p-0">
                        <div class="table-responsive">
                            <table class="table table-hover align-middle mb-0">
                                <thead class="bg-light">
                                    <tr>
                                        <th class="ps-4 text-secondary small text-uppercase fw-bold">Fecha</th>
                                        <th class="text-secondary small text-uppercase fw-bold">Calorías</th>
                                        <th class="text-secondary small text-uppercase fw-bold">Proteínas</th>
                                        <th class="text-secondary small text-uppercase fw-bold">Carbos</th>
                                        <th class="pe-4 text-end text-secondary small text-uppercase fw-bold">Costo</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr v-for="dia in statsData.consumo_diario" :key="dia.fecha" style="cursor: default;">
                                        <td class="ps-4 fw-medium text-dark">{{ dia.fecha }}</td>
                                        <td>
                                            <div class="d-flex align-items-center">
                                                <div class="progress flex-grow-1 me-2" style="height: 6px; width: 60px; background-color: #e9ecef;">
                                                    <div class="progress-bar bg-success rounded-pill" role="progressbar" :style="{width: Math.min(100, (dia.calorias/500)*100) + '%'}"></div>
                                                </div>
                                                <span class="small fw-bold text-muted">{{ dia.calorias }}</span>
                                            </div>
                                        </td>
                                        <td><span class="badge bg-primary-subtle text-primary rounded-pill px-3">{{ dia.proteinas }} g</span></td>
                                        <td><span class="badge bg-warning-subtle text-warning-emphasis rounded-pill px-3">{{ dia.carbos }} g</span></td>
                                        <td class="pe-4 text-end fw-bold text-success">{{ formatCurrency(dia.costo) }}</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>

            <div v-else-if="!isLoading" class="text-center py-5 my-5 opacity-50">
                <i class="fas fa-chart-pie fa-4x mb-3 text-muted"></i>
                <h4 class="text-muted">Selecciona un perfil arriba</h4>
                <p class="text-muted small">Para visualizar los datos nutricionales y financieros.</p>
            </div>
        </div>
        
        <div v-else-if="canViewBasic" class="card p-5 text-center shadow-sm border-0 rounded-4">
            <div class="mb-4">
                <i class="fas fa-chart-simple fa-3x text-primary-nb mb-3"></i>
                <h3 class="fw-bold text-dark">Resumen General</h3>
                <p class="text-muted">Promedios globales de todas tus loncheras confirmadas.</p>
            </div>
            
            <div class="row justify-content-center g-4 mb-5">
                <div class="col-md-3">
                    <div class="p-4 border border-success border-opacity-25 rounded-4 bg-success-subtle">
                        <h6 class="text-success text-uppercase small fw-bold mb-2">Calorías</h6>
                        <strong class="display-6 text-dark">{{ basicStats.avg_kcal }}</strong>
                        <span class="d-block text-muted small">kcal / prom</span>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="p-4 border border-primary border-opacity-25 rounded-4 bg-primary-subtle">
                        <h6 class="text-primary text-uppercase small fw-bold mb-2">Proteínas</h6>
                        <strong class="display-6 text-dark">{{ basicStats.avg_proteinas }}</strong>
                        <span class="d-block text-muted small">g / prom</span>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="p-4 border border-warning border-opacity-25 rounded-4 bg-warning-subtle">
                        <h6 class="text-warning-emphasis text-uppercase small fw-bold mb-2">Carbos</h6>
                        <strong class="display-6 text-dark">{{ basicStats.avg_carbos }}</strong>
                        <span class="d-block text-muted small">g / prom</span>
                    </div>
                </div>
            </div>

            <div class="bg-dark text-white p-4 rounded-4 mx-auto" style="max-width: 600px;">
                <h5 class="fw-bold mb-2">¿Quieres ver la evolución diaria?</h5>
                <p class="small opacity-75 mb-3">El Plan Premium incluye gráficas de tendencia, desglose por hijo y alertas avanzadas.</p>
                <button class="btn btn-warning fw-bold text-dark rounded-pill px-4" @click="goToPlans">
                    <i class="fas fa-crown me-2"></i> Mejorar a Premium
                </button>
            </div>
        </div>
        
        <div v-else class="card p-5 text-center border-0 shadow-sm rounded-4">
             <i class="fas fa-lock text-secondary mb-3" style="font-size: 48px;"></i>
             <h4 class="fw-bold text-dark">Acceso Restringido</h4>
             <p class="text-muted">Actualiza tu plan para desbloquear el módulo de estadísticas.</p>
        </div>
    </main>
</template>

<style scoped>
.bg-light-subtle { background-color: #f8f9fa !important; }
.bg-success-subtle { background-color: #e8f5e9 !important; }
.bg-primary-subtle { background-color: #e3f2fd !important; }
.bg-warning-subtle { background-color: #fff8e1 !important; }

.ls-1 { letter-spacing: 1px; }
.card-hover { transition: transform 0.2s, box-shadow 0.2s; }
.card-hover:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(0,0,0,0.05) !important; }

.select-card { background: white; border-left: 5px solid #4CAF50 !important; }

.pointer-events-none { pointer-events: none; }

.animate-fade-in { animation: fadeIn 0.5s ease-in-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

/* Table Styles */
.table th { font-size: 0.75rem; border-bottom: 0; padding-top: 1rem; padding-bottom: 1rem; }
.table td { border-bottom: 1px solid #f0f0f0; padding-top: 1rem; padding-bottom: 1rem; }
.table tr:last-child td { border-bottom: 0; }
</style>
