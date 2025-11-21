<script setup>
import { defineProps, defineEmits } from 'vue';

const props = defineProps({
  food: {
    type: Object,
    required: true
  },
  formatCurrency: {
    type: Function,
    required: true
  }
});

const emit = defineEmits(['add-food']);

const addFood = () => {
    emit('add-food', props.food.id);
};

function getCategoryBadgeClass(cat) {
    const classes = {
        'Granos': 'bg-warning text-dark',
        'Verduras': 'bg-success',
        'Frutas': 'bg-danger',
        'Lácteos': 'bg-info text-dark',
        'Proteínas': 'bg-primary',
        'Grasas': 'bg-secondary',
        'Otros': 'bg-secondary'
    };
    return classes[cat] || 'bg-secondary';
}
</script>

<template>
  <div class="d-flex justify-content-between align-items-center p-2 border-bottom">
    <div class="d-flex align-items-center">
        <img :src="food.imagen_url || 'https://via.placeholder.com/40'" class="rounded me-3" style="width: 40px; height: 40px; object-fit: cover;">
        <div>
            <strong>{{ food.nombre }}</strong>
            <span :class="['badge', 'ms-2', 'small', getCategoryBadgeClass(food.categoria)]" style="font-size: 0.65rem;">{{ food.categoria }}</span>
            <div class="small text-muted">
                {{ food.kcal }} kcal | {{ formatCurrency(food.costo) }}/u
            </div>
        </div>
    </div>
    <button class="btn btn-sm bg-primary-nb text-white" @click="addFood" title="Agregar a la lonchera">
        <i class="fas fa-plus"></i>
    </button>
  </div>
</template>
