<script setup>
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { hasRequiredMembership } from '@/utils/user';
import { getCalorieGoal } from '@/utils/nutrition';

const props = defineProps({
  hijo: { type: Object, required: true }
});

const emit = defineEmits(['view-detail', 'delete-hijo', 'edit-hijo']);
const router = useRouter();

const canCreateLunchbox = hasRequiredMembership('Premium');
const canManageRestrictions = hasRequiredMembership('Premium');

// Calcular edad
const edad = computed(() => {
    if (!props.hijo.fecha_nacimiento) return 'Sin edad';
    const nacimiento = new Date(props.hijo.fecha_nacimiento);
    const hoy = new Date();
    let edadAnios = hoy.getFullYear() - nacimiento.getFullYear();
    const mes = hoy.getMonth() - nacimiento.getMonth();
    if (mes < 0 || (mes === 0 && hoy.getDate() < nacimiento.getUTCDate())) edadAnios--;
    return edadAnios + (edadAnios === 1 ? ' año' : ' años');
});

// Avatar Inteligente
const avatarSrc = computed(() => {
    if (props.hijo.imagen_url && props.hijo.imagen_url.length > 5) return props.hijo.imagen_url;
    return `https://ui-avatars.com/api/?name=${encodeURIComponent(props.hijo.nombre)}&background=random&color=fff&size=150&bold=true`;
});

const handleImageError = (e) => {
    e.target.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(props.hijo.nombre)}&background=random&color=fff&size=150&bold=true`;
};

// --- LÓGICA DE CALORÍAS Y COLOR ---
const promedioCalorias = computed(() => props.hijo.promedio_calorias || 0);
const metaCalorias = computed(() => getCalorieGoal(props.hijo.fecha_nacimiento));
const porcentajeBarra = computed(() => Math.min(100, (promedioCalorias.value / metaCalorias.value) * 100));

// Determinamos el estado (bajo, ideal, alto) para usar colores
const estadoNutricional = computed(() => {
    if (promedioCalorias.value === 0) return 'neutral';
    if (promedioCalorias.value > 550) return 'danger'; // Rojo
    if (promedioCalorias.value < 250) return 'warning'; // Amarillo
    return 'success'; // Verde
});

// Colores dinámicos para la barra y el encabezado
const colorClasses = computed(() => {
    const map = {
        neutral: { bar: 'bg-secondary', header: 'header-neutral', badge: 'text-bg-light' },
        danger:  { bar: 'bg-danger',    header: 'header-danger',  badge: 'text-bg-danger bg-opacity-75' },
        warning: { bar: 'bg-warning',   header: 'header-warning', badge: 'text-bg-warning bg-opacity-75 text-dark' },
        success: { bar: 'bg-success',   header: 'header-success', badge: 'text-bg-success bg-opacity-75' },
    };
    return map[estadoNutricional.value];
});

const textoEstadoNutricional = computed(() => {
    if (promedioCalorias.value === 0) return 'Sin datos recientes';
    return `${promedioCalorias.value.toFixed(0)} kcal`;
});

// Acciones
const viewHijoDetail = () => emit('view-detail', props.hijo.id);
const deleteHijo = () => emit('delete-hijo', props.hijo.id);
const editHijo = () => emit('edit-hijo', props.hijo);
const goToCreateLunchbox = () => router.push('/crear-lonchera?hijoId=' + props.hijo.id);
const goToManageRestrictions = () => router.push('/restricciones?hijoId=' + props.hijo.id);
</script>

<template>
  <div class="card h-100 border-0 card-life">
    <div class="card-header-strip" :class="colorClasses.header"></div>

    <div class="card-body text-center pt-0 pb-4 px-4 position-relative d-flex flex-column">
        
        <div class="avatar-wrapper mx-auto">
            <img :src="avatarSrc" @error="handleImageError" class="avatar-img" alt="Avatar">
            
            <div class="avatar-actions">
                <button class="btn-floating btn-edit" @click.stop="editHijo" title="Editar">
                    <i class="fas fa-pencil-alt"></i>
                </button>
                <button class="btn-floating btn-delete" @click.stop="deleteHijo" title="Eliminar">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        </div>

        <h5 class="child-name mb-1">{{ hijo.nombre }}</h5>
        <div class="mb-4">
            <span class="badge rounded-pill fw-normal px-3 py-2" style="background-color: #f0f2f5; color: #6c757d; font-size: 0.85rem;">
                Letra: {{ edad }}
            </span>
        </div>

        <div class="w-100 mb-4 px-1">
            <div class="d-flex justify-content-between small mb-2 fw-bold text-muted" style="font-size: 0.75rem;">
                <span>Promedio Diario</span>
                <span :class="['badge', colorClasses.badge]">{{ textoEstadoNutricional }}</span>
            </div>
            <div class="progress progress-thick">
                <div :class="['progress-bar', 'rounded-pill', colorClasses.bar]" role="progressbar" :style="{ width: porcentajeBarra + '%' }"></div>
            </div>
            <div class="d-flex justify-content-between small mt-1 text-muted fst-italic" style="font-size: 0.7rem;">
                <span>0</span><span>Meta: {{ metaCalorias }} kcal</span>
            </div>
        </div>

        <div class="d-flex justify-content-center gap-3 w-100 mb-4 mt-auto">
            <div class="stat-bubble" title="Loncheras Activas">
                <i class="fas fa-box text-success fs-5"></i>
                <div>
                    <span class="d-block fw-bold fs-5 line-height-1">{{ hijo.loncheras_activas }}</span>
                    <small class="text-muted" style="font-size: 0.7rem;">Activas</small>
                </div>
            </div>
            <div class="stat-bubble" title="Restricciones">
                <i class="fas fa-hand-paper text-danger fs-5"></i>
                <div>
                    <span class="d-block fw-bold fs-5 line-height-1">{{ hijo.restricciones_count }}</span>
                    <small class="text-muted" style="font-size: 0.7rem;">Restr.</small>
                </div>
            </div>
        </div>

        <div class="d-grid gap-2 w-100">
             <button 
                :disabled="!canCreateLunchbox"
                class="btn btn-hero rounded-pill shadow-sm py-2 text-white fw-bold"
                @click="goToCreateLunchbox"
            >
                <i class="fas fa-plus-circle me-2"></i> Crear Lonchera
            </button>
            
            <div class="d-flex gap-2">
                <button class="btn btn-light text-primary fw-bold rounded-pill shadow-sm btn-sm flex-grow-1 py-2 border" @click="viewHijoDetail">
                    <i class="fas fa-chart-pie me-1"></i> Stats
                </button>
                <button v-if="canManageRestrictions" class="btn btn-light text-secondary fw-bold rounded-pill shadow-sm btn-sm flex-grow-1 py-2 border" @click="goToManageRestrictions">
                    <i class="fas fa-shield-alt me-1"></i> Restr.
                </button>
            </div>
        </div>
    </div>
  </div>
</template>

<style scoped>
/* --- Tarjeta con Vida --- */
.card-life {
    border-radius: 24px;
    overflow: hidden; /* Para recortar la franja superior */
    background: #fff;
    box-shadow: 0 10px 25px -5px rgba(0,0,0,0.07), 0 5px 10px -3px rgba(0,0,0,0.04); /* Sombra suave moderna */
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
}
.card-life:hover {
    transform: translateY(-8px); /* Efecto de flotar al pasar el mouse */
    box-shadow: 0 20px 35px -10px rgba(0,0,0,0.15);
}

/* --- Franja Superior de Color --- */
.card-header-strip { height: 70px; width: 100%; }
.header-neutral { background: linear-gradient(135deg, #e9ecef, #dee2e6); }
.header-success { background: linear-gradient(135deg, #4CAF50, #8BC34A); }
.header-warning { background: linear-gradient(135deg, #FFC107, #FFD54F); }
.header-danger  { background: linear-gradient(135deg, #F44336, #E57373); }

/* --- Avatar Destacado --- */
.avatar-wrapper {
    width: 120px; height: 120px;
    margin-top: -60px; /* Hacemos que suba y pise la franja de color */
    margin-bottom: 15px;
    position: relative; z-index: 2;
}
.avatar-img {
    width: 100%; 
    height: 100%; 
    object-fit: cover; 
    /* rounded-circle ELIMINADO - Ya usamos border-radius */
    border-radius: 50%;
    border: 5px solid #fff; /* Borde blanco grueso */
    box-shadow: 0 5px 15px rgba(0,0,0,0.08);
    background-color: #fff;
}

/* --- Botones Flotantes de Edición --- */
.avatar-actions {
    position: absolute; bottom: 5px; right: -5px;
    display: flex; gap: 8px;
    opacity: 0; transform: translateY(10px); transition: all 0.3s ease;
}
.card-life:hover .avatar-actions { opacity: 1; transform: translateY(0); } /* Aparecen al pasar el mouse */

.btn-floating {
    width: 32px; height: 32px; border-radius: 50%; border: none;
    display: flex; align-items: center; justify-content: center;
    font-size: 14px; color: white;
    box-shadow: 0 4px 8px rgba(0,0,0,0.15); border: 2px solid #fff;
    transition: transform 0.2s;
}
.btn-floating:hover { transform: scale(1.15); }
.btn-edit { background: linear-gradient(135deg, #2196F3, #4FC3F7); }
.btn-delete { background: linear-gradient(135deg, #F44336, #E57373); }

/* --- Tipografía --- */
.child-name { font-weight: 800; color: #2c3e50; letter-spacing: -0.5px; font-size: 1.35rem;}

/* --- Barra de Progreso Gordita --- */
.progress-thick {
    height: 16px; border-radius: 12px;
    background-color: #edf2f7; /* Gris muy claro */
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.05);
    overflow: hidden;
}

/* --- Burbujas de Estadísticas --- */
.stat-bubble {
    background-color: #f8f9fa; border: 1px solid #e9ecef;
    padding: 10px 18px; border-radius: 16px;
    display: flex; align-items: center; gap: 12px;
    text-align: left;
}
.line-height-1 { line-height: 1; }

/* --- Botón Héroe --- */
.btn-hero {
    background: linear-gradient(135deg, #4CAF50, #45a049); border: none;
    transition: all 0.3s ease; font-size: 1rem;
}
.btn-hero:hover:not(:disabled) {
    background: linear-gradient(135deg, #45a049, #388e3c);
    transform: translateY(-2px); box-shadow: 0 6px 15px rgba(76, 175, 80, 0.3);
}
.btn-hero:disabled { background: #e0e0e0; color: #9e9e9e; cursor: not-allowed; transform: none; box-shadow: none;}

</style>

