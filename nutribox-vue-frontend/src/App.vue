<script setup>
import { RouterView, useRoute } from 'vue-router'
import AppLayout from '@/components/AppLayout.vue' // <-- IMPORTA EL LAYOUT
import { computed } from 'vue'

const route = useRoute();

// ### INICIO DE LA MODIFICACIÓN ###
// Determina si la ruta actual debe usar el layout (ninguna de estas rutas)
const useLayout = computed(() => {
  return route.name !== 'login' && route.name !== 'register' && route.name !== 'home';
});
// ### FIN DE LA MODIFICACIÓN ###
</script>

<template>
  <AppLayout v-if="useLayout">
    <RouterView />
  </AppLayout>

  <RouterView v-else />
</template>

<style scoped>
/* Puedes quitar los estilos aquí si ya están en main.css */
</style>
