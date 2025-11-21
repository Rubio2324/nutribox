<script setup>
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { hasRequiredMembership } from '@/utils/user';

const props = defineProps({
  hijo: {
    type: Object,
    required: true
  }
});

const emit = defineEmits(['view-detail', 'delete-hijo', 'edit-hijo']);
const router = useRouter();

const canCreateLunchbox = hasRequiredMembership('Premium');
const canManageRestrictions = hasRequiredMembership('Premium');

// Calcular edad
const edad = computed(() => {
    if (!props.hijo.fecha_nacimiento) return 'Edad no definida';
    const hoy = new Date();
    const nacimiento = new Date(props.hijo.fecha_nacimiento);
    let edadAnios = hoy.getFullYear() - nacimiento.getFullYear();
    const mes = hoy.getMonth() - nacimiento.getMonth();
    if (mes < 0 || (mes === 0 && hoy.getDate() < nacimiento.getDate())) {
        edadAnios--;
    }
    return `${edadAnios} años`;
});

// Avatar Inteligente
const avatarSrc = computed(() => {
    if (props.hijo.imagen_url && props.hijo.imagen_url.trim() !== '') return props.hijo.imagen_url;
    return `https://ui-avatars.com/api/?name=${encodeURIComponent(props.hijo.nombre)}&background=random&color=fff&size=150&font-size=0.5`;
});

const nivelNutricional = computed(() => {
    const total = props.hijo.loncheras_activas || 0;
    const porcentaje = Math.min(100, (total / 10) * 100); 
    return porcentaje;
});

const viewHijoDetail = () => { emit('view-detail', props.hijo.id); };
const deleteHijo = () => { emit('delete-hijo', props.hijo.id); };
const editHijo = () => { emit('edit-hijo', props.hijo); }; // Evento de editar
const goToCreateLunchbox = () => { router.push('/crear-lonchera?hijoId=' + props.hijo.id); };
const goToManageRestrictions = () => { router.push('/restricciones?hijoId=' + props.hijo.id); };

const handleImageError = (e) => {
    e.target.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(props.hijo.nombre)}&background=random&color=fff`;
};
</script>

<template>
  <div class="card h-100 border-0 card-shadow card-hover text-center p-4" style="border-radius: 24px;">
    
    <div class="position-relative mx-auto mb-3" style="width: 100px; height: 100px;">
        <img 
            :src="avatarSrc" 
            @error="handleImageError"
            class="rounded-circle w-100 h-100 object-fit-cover shadow-sm border border-4 border-white"
            alt="Avatar"
        >
        <button class="btn btn-sm btn-danger position-absolute top-0 end-0 rounded-circle shadow-sm p-1 action-btn" 
                @click.stop="deleteHijo" title="Eliminar">
            <i class="fas fa-times"></i>
        </button>
        
        <button class="btn btn-sm btn-primary position-absolute bottom-0 end-0 rounded-circle shadow-sm p-1 action-btn" 
                style="right: -5px; bottom: 5px;"
                @click.stop="editHijo" title="Editar">
            <i class="fas fa-pencil-alt"></i>
        </button>
    </div>

    <h5 class="fw-bold text-dark mb-0">{{ hijo.nombre }}</h5>
    <p class="text-muted small mb-3">{{ edad }}</p>

    <div class="w-100 mb-4 px-2">
        <div class="progress" style="height: 8px; border-radius: 10px; background-color: #e9ecef;">
            <div 
                class="progress-bar bg-success rounded-pill" 
                role="progressbar" 
                :style="{ width: nivelNutricional + '%' }"
            ></div>
        </div>
        <small class="text-muted d-block mt-1" style="font-size: 0.75rem;">Nivel Nutricional</small>
    </div>

    <div class="d-flex justify-content-around w-100 mb-4">
        <div class="text-center" title="Loncheras Activas">
            <i class="fas fa-box text-success mb-1"></i>
            <span class="d-block fw-bold small">{{ hijo.loncheras_activas }}</span>
        </div>
        <div class="text-center" title="Restricciones">
            <i class="fas fa-ban text-danger mb-1"></i>
            <span class="d-block fw-bold small">{{ hijo.restricciones_count }}</span>
        </div>
    </div>

    <div class="d-grid gap-2 w-100">
        <button class="btn btn-light text-primary fw-bold rounded-pill shadow-sm btn-sm" @click="viewHijoDetail">
            <i class="fas fa-chart-bar me-1"></i> Ver Estadísticas
        </button>
        
        <button 
            :disabled="!canCreateLunchbox"
            :class="['btn', 'rounded-pill', 'shadow-sm', 'btn-sm', canCreateLunchbox ? 'btn-outline-success' : 'btn-secondary']"
            @click="goToCreateLunchbox"
        >
            <i class="fas fa-plus me-1"></i> Crear Lonchera
        </button>

        <button 
            v-if="canManageRestrictions"
            class="btn btn-outline-secondary rounded-pill btn-sm border-0"
            @click="goToManageRestrictions"
        >
            <i class="fas fa-shield-alt me-1"></i> Restricciones
        </button>
    </div>
  </div>
</template>

<style scoped>
.card-shadow { box-shadow: 0 10px 30px rgba(0,0,0,0.05); }
.card-hover { transition: transform 0.3s ease; }
.card-hover:hover { transform: translateY(-5px); }
.object-fit-cover { object-fit: cover; }
.action-btn { width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; font-size: 12px; }
</style>
