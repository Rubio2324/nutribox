<template>
  <div class="card border-0 shadow-sm h-100 restriction-card overflow-hidden">
    <div class="card-body p-3 d-flex align-items-center position-relative z-1">
      <div :class="['icon-box', 'me-3', 'rounded-circle', typeColorClass, 'd-flex', 'align-items-center', 'justify-content-center', 'flex-shrink-0']" style="width: 48px; height: 48px;">
        <i :class="['fas', typeIconClass, 'fs-5']"></i>
      </div>
      
      <div class="flex-grow-1 overflow-hidden pe-2">
        <h6 class="mb-1 fw-bold text-dark text-truncate">
          {{ restriction.tipo === 'alergia' ? 'Alergia Detectada' : 'Alimento Prohibido' }}
        </h6>
        <p class="mb-0 text-secondary small text-truncate fw-medium" :title="displayText">
          {{ displayText }}
        </p>
      </div>

      <button class="btn btn-link text-danger p-2 delete-btn flex-shrink-0" @click="$emit('delete-restriction', restriction.id)" title="Eliminar">
        <div class="bg-danger-subtle rounded-circle d-flex align-items-center justify-content-center" style="width: 32px; height: 32px;">
            <i class="fas fa-trash-alt fa-xs"></i>
        </div>
      </button>
    </div>
    <div :class="['position-absolute', 'top-0', 'start-0', 'h-100', typeColorBgClass]" style="width: 6px;"></div>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
    restriction: {
        type: Object,
        required: true
    }
});

defineEmits(['delete-restriction']);

const displayText = computed(() => {
    if (props.restriction.tipo === 'alergia') {
        return props.restriction.alimento_nombre || 'Alimento desconocido';
    }
    return `Contiene: "${props.restriction.texto}"`;
});

const typeIconClass = computed(() => {
    return props.restriction.tipo === 'alergia' ? 'fa-exclamation-triangle' : 'fa-ban';
});

const typeColorClass = computed(() => {
    return props.restriction.tipo === 'alergia' ? 'text-danger bg-danger-subtle' : 'text-warning text-dark bg-warning-subtle';
});

const typeColorBgClass = computed(() => {
    return props.restriction.tipo === 'alergia' ? 'bg-danger' : 'bg-warning';
});
</script>

<style scoped>
.restriction-card {
    transition: transform 0.2s, box-shadow 0.2s;
    border-radius: 16px;
    background: white;
}
.restriction-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08) !important;
}
.delete-btn { opacity: 0.7; transition: all 0.2s; }
.delete-btn:hover { opacity: 1; transform: scale(1.1); }
.bg-danger-subtle { background-color: #ffebe9 !important; }
.bg-warning-subtle { background-color: #fff8e1 !important; }
</style>
