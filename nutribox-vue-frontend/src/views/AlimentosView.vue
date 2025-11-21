<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { isAdmin } from '@/utils/user'; 

const foods = ref([]);
const isLoading = ref(true);
const searchTerm = ref('');
const filterCategory = ref(''); // <--- NUEVO FILTRO

const isUserAdmin = computed(() => isAdmin()); 
const CATEGORIAS = ["Granos", "Verduras", "Frutas", "Lácteos", "Proteínas", "Grasas", "Otros"];

// Función para agrupar alimentos por categoría
const groupedFoods = computed(() => {
    // Filtrar primero por texto
    let filtered = foods.value;
    if (searchTerm.value) {
        filtered = filtered.filter(f => f.nombre.toLowerCase().includes(searchTerm.value.toLowerCase()));
    }
    // Filtrar por categoría seleccionada
    if (filterCategory.value) {
        filtered = filtered.filter(f => f.categoria === filterCategory.value);
    }

    // Agrupar
    const groups = {};
    CATEGORIAS.forEach(cat => groups[cat] = []);
    // Asegurar que "Otros" esté
    if (!groups["Otros"]) groups["Otros"] = [];

    filtered.forEach(food => {
        const cat = food.categoria || "Otros";
        if (groups[cat]) {
            groups[cat].push(food);
        } else {
            groups["Otros"].push(food);
        }
    });

    return groups;
});

const hasFoods = computed(() => {
    return Object.values(groupedFoods.value).some(arr => arr.length > 0);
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
        html: `
            <div class="text-center mb-3">
                <img src="${food.imagen_url || 'https://via.placeholder.com/150'}" style="width: 100px; height: 100px; object-fit: cover; border-radius: 8px;">
                <br><span class="badge bg-info mt-2">${food.categoria}</span>
            </div>
            <div class="text-start">
                <p><strong>Kcal:</strong> ${food.kcal}</p>
                <p><strong>Proteínas:</strong> ${food.proteinas}g</p>
                <p><strong>Carbohidratos:</strong> ${food.carbos}g</p>
                <p><strong>Costo:</strong> ${formatCurrency(food.costo)}</p>
            </div>
        `,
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
            <div class="row g-2">
                <div class="col-md-8">
                    <div class="input-group">
                        <span class="input-group-text bg-white border-end-0"><i class="fas fa-search text-muted"></i></span>
                        <input type="text" class="form-control border-start-0 ps-0" placeholder="Buscar alimento..." v-model="searchTerm">
                    </div>
                </div>
                <div class="col-md-4">
                    <select class="form-select" v-model="filterCategory">
                        <option value="">Todas las Categorías</option>
                        <option v-for="cat in CATEGORIAS" :key="cat" :value="cat">{{ cat }}</option>
                    </select>
                </div>
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <i class="fas fa-spinner fa-spin fa-2x text-primary-nb"></i>
        </div>
        
        <div v-else-if="!hasFoods" class="text-center p-5 text-muted">
            No se encontraron alimentos.
        </div>

        <div v-else>
            <div v-for="(items, category) in groupedFoods" :key="category" class="mb-5">
                <div v-if="items.length > 0">
                    <h4 class="fw-bold text-primary-nb border-bottom pb-2 mb-3">{{ category }}</h4>
                    
                    <div class="card p-0 card-shadow border-0 overflow-hidden">
                        <div class="table-responsive">
                            <table class="table table-hover align-middle mb-0">
                                <thead class="table-light">
                                    <tr>
                                        <th style="width: 80px;">Imagen</th>
                                        <th>Nombre</th>
                                        <th>Info Nutr.</th>
                                        <th>Costo</th>
                                        <th>Acciones</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr v-for="food in items" :key="food.id">
                                        <td><img :src="food.imagen_url || 'https://via.placeholder.com/50'" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;"></td>
                                        <td>{{ food.nombre }} <span v-if="isUserAdmin && !food.activo" class="badge bg-danger">INACTIVO</span></td>
                                        <td><small class="text-muted">{{ food.kcal }} kcal | P: {{ food.proteinas }}g</small></td>
                                        <td>{{ formatCurrency(food.costo) }}</td>
                                        <td>
                                            <button class="btn btn-sm btn-outline-info" @click="viewFoodDetail(food)"><i class="fas fa-eye"></i></button>
                                        </td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </main>
</template>
