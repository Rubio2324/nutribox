<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { isAdmin } from '@/utils/user'; 

const foods = ref([]);
const isLoading = ref(true);
const searchTerm = ref(''); // <-- VARIABLE BUSCADOR

const isUserAdmin = computed(() => isAdmin()); 

// --- FILTRO COMPUTADO ---
const filteredFoods = computed(() => {
    if (!searchTerm.value) return foods.value;
    return foods.value.filter(f => f.nombre.toLowerCase().includes(searchTerm.value.toLowerCase()));
});

function formatCurrency(value) {
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0 }).format(value);
}

async function loadFoods() {
    isLoading.value = true;
    try {
        const filter = isUserAdmin.value ? 'all' : 'true';
        foods.value = await apiService.get('/foods?only_active=' + filter); 
        isLoading.value = false;
    } catch (error) {
        isLoading.value = false;
        Swal.fire('Error', error.message, 'error');
    }
}

onMounted(() => { loadFoods(); });

function viewFoodDetail(food) {
    Swal.fire({
        title: food.nombre,
        html: `<div class="text-center mb-3"><img src="${food.imagen_url || 'https://via.placeholder.com/150'}" style="width: 100px; height: 100px; object-fit: cover; border-radius: 8px;"></div><div class="text-start"><p><strong>Kcal:</strong> ${food.kcal}</p><p><strong>Proteínas:</strong> ${food.proteinas}g</p><p><strong>Costo:</strong> ${formatCurrency(food.costo)}</p></div>`,
        confirmButtonColor: "#4CAF50"
    });
}

const handleFoodAction = (action) => { Swal.fire('Info', `Gestión desde Panel Admin (${action})`, 'info'); }
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <div><h1 class="h3">Catálogo de Alimentos</h1><p class="text-muted">Consulta información nutricional y costos.</p></div>
            <button v-if="isUserAdmin" class="btn btn-primary-nb" @click="handleFoodAction('Agregar')"><i class="fas fa-plus me-1"></i> Agregar (Admin)</button>
        </div>

        <div class="card p-3 mb-4 card-shadow border-0">
            <div class="input-group">
                <span class="input-group-text bg-white border-end-0"><i class="fas fa-search text-muted"></i></span>
                <input type="text" class="form-control border-start-0 ps-0" placeholder="Buscar alimento (ej: Manzana)..." v-model="searchTerm">
            </div>
        </div>

        <div class="card p-4 card-shadow border-0">
            <div v-if="isLoading" class="text-center p-5"><i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i></div>
            
            <div v-else class="table-responsive">
                <table class="table table-hover align-middle">
                    <thead class="table-light">
                        <tr>
                            <th style="width: 80px;">Imagen</th>
                            <th>Nombre</th>
                            <th>Kcal</th>
                            <th>Prot (g)</th>
                            <th>Carb (g)</th>
                            <th>Costo</th>
                            <th>Acciones</th>
                        </tr>
                    </thead>
                    <tbody id="foodsTableBody">
                        <tr v-for="food in filteredFoods" :key="food.id">
                            <td><img :src="food.imagen_url || 'https://via.placeholder.com/50'" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;"></td>
                            <td>{{ food.nombre }} <span v-if="isUserAdmin && !food.activo" class="badge bg-danger">INACTIVO</span></td>
                            <td>{{ food.kcal }}</td><td>{{ food.proteinas }}</td><td>{{ food.carbos }}</td><td>{{ formatCurrency(food.costo) }}</td>
                            <td>
                                <button class="btn btn-sm btn-outline-info" @click="viewFoodDetail(food)"><i class="fas fa-eye"></i></button>
                            </td>
                        </tr>
                        <tr v-if="filteredFoods.length === 0"><td colspan="7" class="text-center text-muted p-4">No se encontraron alimentos.</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </main>
</template>
