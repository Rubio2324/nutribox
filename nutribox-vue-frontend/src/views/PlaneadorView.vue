<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import apiService from '@/services/api.service';
import { getUserDetail } from '@/utils/user';
import authService from '@/services/auth.service';
import { useRouter } from 'vue-router';

const router = useRouter();
const userHijos = ref([]);
const selectedHijoId = ref(null);
const lunchboxes = ref([]);
const isLoading = ref(true);
const currentMonth = ref(new Date());

// --- CALENDARIO LOGIC ---
const weeks = computed(() => {
    const year = currentMonth.value.getFullYear();
    const month = currentMonth.value.getMonth();
    
    const firstDayOfMonth = new Date(year, month, 1);
    const lastDayOfMonth = new Date(year, month + 1, 0);
    
    // Definir "Hoy" sin horas para comparaciones limpias
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const weeksArray = [];
    let currentWeek = [];
    let currentDate = new Date(firstDayOfMonth);

    while (currentDate <= lastDayOfMonth) {
        const dayOfWeek = currentDate.getDay(); // 0 Dom, 6 Sab
        
        if (dayOfWeek >= 1 && dayOfWeek <= 5) {
            const dateStr = currentDate.toISOString().split('T')[0];
            
            // Buscar loncheras
            const dayLunchboxes = lunchboxes.value.filter(lb => lb.fecha === dateStr);
            
            // Calcular estado resumen
            const total = dayLunchboxes.length;
            const confirmadas = dayLunchboxes.filter(l => l.estado === 'Confirmada').length;
            const borradores = dayLunchboxes.filter(l => l.estado === 'Borrador').length;
            
            let statusSummary = null;
            if (total > 0) {
                statusSummary = {
                    total,
                    confirmadas,
                    borradores,
                    isAllConfirmed: total === confirmadas,
                    hasDrafts: borradores > 0
                };
            }

            // Determinar si es un día pasado (para bloquear creación)
            // Creamos una copia de currentDate para comparar porque currentDate muta
            const thisDate = new Date(currentDate);
            thisDate.setHours(0,0,0,0);
            const isPast = thisDate < today;

            currentWeek.push({
                date: thisDate,
                dateStr: dateStr,
                dayName: ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'][dayOfWeek],
                dayNumber: currentDate.getDate(),
                lunchboxes: dayLunchboxes,
                status: statusSummary,
                isPast: isPast // <-- NUEVA BANDERA
            });
        }

        if (dayOfWeek === 5 || currentDate.getTime() === lastDayOfMonth.getTime()) {
            if (currentWeek.length > 0) {
                weeksArray.push({ id: weeksArray.length + 1, days: currentWeek });
                currentWeek = [];
            }
        }
        currentDate.setDate(currentDate.getDate() + 1);
    }
    
    // Filtro visual: Ocultar semanas pasadas SOLO si estamos en el mes actual
    // Si navegamos al pasado (historial), queremos ver todas las semanas.
    const isCurrentMonthView = (today.getMonth() === month) && (today.getFullYear() === year);

    if (isCurrentMonthView) {
        return weeksArray.filter(week => {
            const lastDayOfWeek = week.days[week.days.length - 1].date;
            // No ocultamos días pasados si estamos viendo el historial de meses anteriores
            // Pero en el mes actual, ocultamos semanas que ya terminaron completamente.
            return lastDayOfWeek >= today;
        });
    }
    
    return weeksArray;
});

const monthName = computed(() => {
    return currentMonth.value.toLocaleDateString('es-CO', { month: 'long', year: 'numeric' });
});

const prevMonth = () => {
    currentMonth.value = new Date(currentMonth.value.getFullYear(), currentMonth.value.getMonth() - 1, 1);
    loadLunchboxes();
};

const nextMonth = () => {
    currentMonth.value = new Date(currentMonth.value.getFullYear(), currentMonth.value.getMonth() + 1, 1);
    loadLunchboxes();
};

const loadData = async () => {
    isLoading.value = true;
    const user = getUserDetail();
    if (!user) { authService.logout(); return; }
    
    try {
        userHijos.value = await apiService.get('/children?usuario_id=' + user.id);
        if (userHijos.value.length > 0) {
            selectedHijoId.value = userHijos.value[0].id;
            await loadLunchboxes();
        } else {
            isLoading.value = false;
        }
    } catch (error) {
        console.error(error);
        isLoading.value = false;
    }
};

const loadLunchboxes = async () => {
    if (!selectedHijoId.value) return;
    isLoading.value = true;
    try {
        const allLunchboxes = await apiService.getLunchboxes(selectedHijoId.value);
        const y = currentMonth.value.getFullYear();
        const m = currentMonth.value.getMonth();
        
        lunchboxes.value = allLunchboxes.filter(lb => {
            const [ly, lm] = lb.fecha.split('-'); 
            return parseInt(ly) === y && (parseInt(lm) - 1) === m;
        });
        
        isLoading.value = false;
    } catch (error) {
        console.error(error);
        isLoading.value = false;
    }
};

const planForDate = (day) => {
    // VALIDACIÓN: No permitir planificar en el pasado
    if (day.isPast) return; 
    
    router.push(`/crear-lonchera?hijoId=${selectedHijoId.value}&date=${day.dateStr}`);
};

const viewLunchbox = () => {
    router.push('/mis-loncheras');
};

watch(selectedHijoId, loadLunchboxes);
onMounted(loadData);
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light-subtle">
        
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-center mb-4 gap-3">
            <div>
                <h1 class="h3 fw-bold text-dark mb-0">Planeador Semanal</h1>
                <p class="text-muted mb-0 small text-capitalize">{{ monthName }}</p>
            </div>
            
            <div class="d-flex gap-2 bg-white p-1 rounded-pill shadow-sm">
                <button class="btn btn-light rounded-circle" @click="prevMonth" title="Mes Anterior"><i class="fas fa-chevron-left"></i></button>
                <select class="form-select border-0 bg-transparent fw-bold text-center" v-model="selectedHijoId" style="width: 180px; cursor: pointer;">
                    <option v-for="h in userHijos" :key="h.id" :value="h.id">{{ h.nombre }}</option>
                </select>
                <button class="btn btn-light rounded-circle" @click="nextMonth" title="Mes Siguiente"><i class="fas fa-chevron-right"></i></button>
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
        </div>

        <div v-else class="planner-container">
            
            <div v-for="week in weeks" :key="week.id" class="mb-4 animate-slide-up">
                <h6 class="fw-bold text-muted text-uppercase small ls-1 mb-3 ps-1 d-flex align-items-center">
                    <span class="bg-primary-nb text-white rounded-circle d-flex align-items-center justify-content-center me-2" style="width: 24px; height: 24px; font-size: 0.7rem;">{{ week.id }}</span>
                    Semana del {{ week.days[0].dayNumber }} al {{ week.days[week.days.length-1].dayNumber }}
                </h6>
                
                <div class="row row-cols-1 row-cols-sm-2 row-cols-md-3 row-cols-xl-5 g-3">
                    <div class="col" v-for="day in week.days" :key="day.dateStr">
                        
                        <div v-if="day.status" 
                             class="card h-100 border-0 shadow-sm day-card filled" 
                             :class="{ 'border-warning-custom': day.status.hasDrafts, 'border-success-custom': day.status.isAllConfirmed }"
                             @click="viewLunchbox()">
                            
                            <div class="card-body p-3 d-flex flex-column">
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <span class="fw-bold text-dark">{{ day.dayName }} {{ day.dayNumber }}</span>
                                    <i v-if="day.status.hasDrafts" class="fas fa-exclamation-circle text-warning"></i>
                                    <i v-else class="fas fa-check-circle text-success"></i>
                                </div>

                                <div class="mt-auto text-center">
                                    <div v-if="day.status.total === 1">
                                        <div :class="['rounded-3 py-2 px-1 small fw-bold text-truncate', day.status.isAllConfirmed ? 'bg-success-subtle text-success' : 'bg-warning-subtle text-warning-emphasis']">
                                            <i class="fas fa-utensils me-1"></i> {{ day.status.isAllConfirmed ? 'Consumida' : 'Borrador' }}
                                        </div>
                                    </div>
                                    <div v-else>
                                        <div class="bg-primary-subtle text-primary rounded-3 py-2 px-1 small fw-bold mb-1">
                                            <i class="fas fa-layer-group me-1"></i> {{ day.status.total }} Loncheras
                                        </div>
                                    </div>
                                </div>
                            </div>
                            
                            <button v-if="!day.isPast" 
                                    class="btn-mini-add position-absolute top-0 end-0 m-1 rounded-circle bg-white text-primary border shadow-sm" 
                                    @click.stop="planForDate(day)" 
                                    title="Agregar otra lonchera">
                                <i class="fas fa-plus fa-xs"></i>
                            </button>
                        </div>

                        <div v-else 
                             class="card h-100 border-0 day-card"
                             :class="day.isPast ? 'past' : 'empty'"
                             @click="planForDate(day)">
                             
                            <div class="card-body p-3 d-flex flex-column justify-content-center align-items-center text-center">
                                <span :class="['fw-medium mb-2', day.isPast ? 'text-muted opacity-50' : 'text-muted']">{{ day.dayName }} {{ day.dayNumber }}</span>
                                
                                <div v-if="!day.isPast">
                                    <div class="btn-add-circle bg-light text-muted rounded-circle d-flex align-items-center justify-content-center mb-1">
                                        <i class="fas fa-plus"></i>
                                    </div>
                                    <small class="text-muted" style="font-size: 0.7rem;">Planificar</small>
                                </div>

                                <div v-else class="opacity-25">
                                    <i class="fas fa-ban mb-1"></i>
                                    <small class="d-block" style="font-size: 0.65rem;">Sin registro</small>
                                </div>
                            </div>
                        </div>

                    </div>
                </div>
            </div>
            
            <div v-if="weeks.length === 0" class="text-center p-5">
                <div class="bg-light rounded-4 p-4 d-inline-block">
                    <i class="fas fa-calendar-check fa-3x text-success opacity-50 mb-3"></i>
                    <h5 class="fw-bold text-dark">¡Todo al día!</h5>
                    <p class="text-muted small mb-0">No hay semanas activas restantes en este mes.</p>
                </div>
            </div>

        </div>
    </main>
</template>

<style scoped>
.ls-1 { letter-spacing: 1px; }
.bg-light-subtle { background-color: #f8f9fa !important; }
.bg-success-subtle { background-color: #e8f5e9 !important; }
.bg-warning-subtle { background-color: #fff8e1 !important; }
.bg-primary-subtle { background-color: #e3f2fd !important; }
.bg-primary-nb { background-color: #4CAF50 !important; }

.day-card {
    border-radius: 16px;
    transition: transform 0.2s, box-shadow 0.2s;
    min-height: 120px;
    position: relative;
}

/* Estilos Día Futuro (Clickable) */
.day-card.empty {
    background-color: transparent;
    border: 2px dashed #e0e0e0 !important;
    cursor: pointer;
}
.day-card.empty:hover {
    border-color: #4CAF50 !important;
    background-color: #fff;
    transform: translateY(-3px);
    box-shadow: 0 8px 15px rgba(0,0,0,0.08) !important;
}
.day-card.empty:hover .btn-add-circle {
    background-color: #4CAF50 !important;
    color: white !important;
}

/* Estilos Día Pasado (Bloqueado) */
.day-card.past {
    background-color: #f1f1f1; /* Gris claro */
    border: 1px solid #e0e0e0 !important;
    cursor: default; /* No manito */
}

/* Estilos Día Lleno */
.day-card.filled {
    background: white;
    border-left: 5px solid transparent;
    cursor: pointer;
}
.day-card.filled:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 15px rgba(0,0,0,0.08) !important;
}

.border-success-custom { border-left-color: #4CAF50 !important; }
.border-warning-custom { border-left-color: #FF9800 !important; }

.btn-add-circle { width: 35px; height: 35px; transition: all 0.2s; }
.btn-mini-add { width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; opacity: 0; transition: opacity 0.2s; }
.day-card.filled:hover .btn-mini-add { opacity: 1; }
.btn-mini-add:hover { background-color: #e3f2fd !important; }

.animate-slide-up { animation: slideUp 0.4s ease-out forwards; }
@keyframes slideUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
</style>

