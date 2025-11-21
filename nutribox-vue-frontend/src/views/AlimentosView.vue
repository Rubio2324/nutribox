<script setup>
import { ref, onMounted, computed } from 'vue';
import Swal from 'sweetalert2';
import apiService from '@/services/api.service';
import { isAdmin } from '@/utils/user'; 

const foods = ref([]);
const isLoading = ref(true);
const searchTerm = ref('');
const filterCategory = ref('');

const isUserAdmin = computed(() => isAdmin()); 
const CATEGORIAS = ["Granos", "Verduras", "Frutas", "Lácteos", "Proteínas", "Grasas", "Otros"];

// --- LÓGICA DEL TOP 10 ---
const topHealthyFoods = computed(() => {
    return [...foods.value]
        .sort((a, b) => b.proteinas - a.proteinas)
        .slice(0, 10);
});

// --- LÓGICA GRID CONTINUO ---
const processedFoods = computed(() => {
    let result = [...foods.value];

    if (searchTerm.value) {
        const lower = searchTerm.value.toLowerCase();
        result = result.filter(f => f.nombre.toLowerCase().includes(lower));
    }
    if (filterCategory.value) {
        result = result.filter(f => f.categoria === filterCategory.value);
    }

    // Ordenar por Categoría si no hay búsqueda
    if (!searchTerm.value) {
        result.sort((a, b) => {
            const catA = a.categoria || 'zz';
            const catB = b.categoria || 'zz';
            if (catA === catB) return a.nombre.localeCompare(b.nombre);
            const idxA = CATEGORIAS.indexOf(catA);
            const idxB = CATEGORIAS.indexOf(catB);
            return (idxA === -1 ? 999 : idxA) - (idxB === -1 ? 999 : idxB);
        });
    }

    return result;
});

function formatCurrency(value) {
    return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 0 }).format(value);
}

function getCategoryColor(cat) {
    const colors = {
        'Granos': 'bg-warning text-dark',
        'Verduras': 'bg-success text-white',
        'Frutas': 'bg-danger text-white',
        'Lácteos': 'bg-info text-dark',
        'Proteínas': 'bg-primary text-white',
        'Grasas': 'bg-secondary text-white',
        'Otros': 'bg-light text-dark border'
    };
    return colors[cat] || 'bg-light text-dark border';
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
                <img src="${food.imagen_url || 'https://via.placeholder.com/150'}" style="width: 150px; height: 150px; object-fit: cover; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
                <br><span class="badge mt-3 ${getCategoryColor(food.categoria)} px-3 py-2">${food.categoria}</span>
            </div>
            <div class="text-start bg-light p-3 rounded-3">
                <div class="d-flex justify-content-between mb-2 border-bottom pb-2"><span>Calorías:</span> <strong>${food.kcal} kcal</strong></div>
                <div class="d-flex justify-content-between mb-2 border-bottom pb-2"><span>Proteínas:</span> <strong>${food.proteinas} g</strong></div>
                <div class="d-flex justify-content-between mb-2 border-bottom pb-2"><span>Carbohidratos:</span> <strong>${food.carbos} g</strong></div>
                <div class="d-flex justify-content-between mt-3"><span class="fs-5">Costo:</span> <strong class="fs-5 text-success">${formatCurrency(food.costo)}</strong></div>
            </div>
        `,
        confirmButtonColor: "#4CAF50",
        confirmButtonText: "Cerrar"
    });
}

const handleFoodAction = (action) => { Swal.fire('Info', `Gestión desde Panel Admin (${action})`, 'info'); }
</script>

<template>
    <main class="flex-grow-1 p-4 bg-light">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-5 gap-3">
            <div>
                <h1 class="h3 fw-bold text-dark mb-1">Catálogo de Alimentos</h1>
                <p class="text-muted mb-0">Explora las opciones nutritivas disponibles.</p>
            </div>
            
            <div class="d-flex gap-2 flex-column flex-sm-row">
                <div class="input-group card-shadow rounded-3 overflow-hidden" style="min-width: 250px;">
                    <span class="input-group-text bg-white border-0 ps-3"><i class="fas fa-search text-muted"></i></span>
                    <input type="text" class="form-control border-0 py-2" placeholder="Buscar..." v-model="searchTerm">
                </div>
                
                <select class="form-select card-shadow border-0 py-2 rounded-3" v-model="filterCategory" style="min-width: 180px; cursor: pointer;">
                    <option value="">Todas las Categorías</option>
                    <option v-for="cat in CATEGORIAS" :key="cat" :value="cat">{{ cat }}</option>
                </select>

                <button v-if="isUserAdmin" class="btn btn-primary-nb text-white px-3 rounded-3 shadow-sm" @click="handleFoodAction('Agregar')">
                    <i class="fas fa-plus"></i>
                </button>
            </div>
        </div>

        <div v-if="isLoading" class="text-center p-5">
            <div class="spinner-border text-primary-nb" role="status"></div>
            <p class="mt-3 text-muted">Cargando catálogo...</p>
        </div>
        
        <div v-else-if="processedFoods.length === 0" class="text-center p-5">
            <i class="fas fa-search fa-3x text-muted opacity-25 mb-3"></i>
            <h4 class="text-muted">No se encontraron alimentos.</h4>
            <p class="text-muted small">Intenta con otros filtros de búsqueda.</p>
        </div>

        <div v-else>
            <section v-if="!searchTerm && !filterCategory && topHealthyFoods.length > 0">
                <div class="d-flex align-items-center mb-3 px-1">
                    <div class="bg-success text-white rounded-circle d-flex align-items-center justify-content-center me-2" style="width: 32px; height: 32px;">
                        <i class="fas fa-medal"></i>
                    </div>
                    <h5 class="fw-bold text-dark mb-0">Top 10 Más Nutritivos</h5>
                </div>
                
                <div class="d-flex overflow-auto pb-4 px-1" style="gap: 1rem; scroll-behavior: smooth;">
                    <div v-for="(food, index) in topHealthyFoods" :key="'top-'+food.id" 
                         class="card border-0 card-shadow position-relative card-hover" 
                         style="min-width: 180px; width: 180px; border-radius: 16px; cursor: pointer;"
                         @click="viewFoodDetail(food)">
                        
                        <div class="position-absolute top-0 start-0 m-2 z-1">
                            <span class="badge bg-warning text-dark shadow-sm rounded-pill">#{{ index + 1 }}</span>
                        </div>

                        <div class="card-img-top position-relative" style="height: 120px; overflow: hidden; border-top-left-radius: 16px; border-top-right-radius: 16px;">
                            <img :src="food.imagen_url || 'https://via.placeholder.com/200x150'" class="w-100 h-100 object-fit-cover">
                            <div class="position-absolute bottom-0 start-0 w-100 p-2 bg-gradient-dark text-white small fw-bold text-center">
                                {{ food.proteinas }}g Proteína
                            </div>
                        </div>
                        
                        <div class="card-body p-3 text-center">
                            <h6 class="card-title fw-bold text-truncate mb-1">{{ food.nombre }}</h6>
                            <small class="text-muted">{{ food.categoria }}</small>
                        </div>
                    </div>
                </div>
            </section>

            <div v-if="!searchTerm && !filterCategory && topHealthyFoods.length > 0" class="position-relative my-5 text-center">
                <hr class="border-secondary opacity-25">
                <span class="position-absolute top-50 start-50 translate-middle bg-light px-3 text-muted small fw-bold text-uppercase tracking-wide">
                    Explora el Catálogo
                </span>
            </div>

            <div class="row row-cols-1 row-cols-sm-2 row-cols-md-3 row-cols-lg-4 row-cols-xl-5 g-3">
                <div v-for="food in processedFoods" :key="food.id" class="col">
                    <div class="card h-100 border-0 card-shadow card-hover" 
                         style="border-radius: 16px; transition: all 0.2s; cursor: pointer;"
                         @click="viewFoodDetail(food)">
                        
                        <div class="position-relative" style="height: 140px; overflow: hidden; border-top-left-radius: 16px; border-top-right-radius: 16px;">
                            <img :src="food.imagen_url || 'https://via.placeholder.com/250'" class="w-100 h-100 object-fit-cover" alt="food">
                            
                            <div class="position-absolute top-0 start-0 m-2">
                                <span :class="['badge', getCategoryColor(food.categoria), 'shadow-sm']" style="font-size: 0.7rem;">
                                    {{ food.categoria }}
                                </span>
                            </div>

                            <div v-if="isUserAdmin && !food.activo" class="position-absolute top-0 end-0 m-2 badge bg-danger">Inactivo</div>
                        </div>
                        
                        <div class="card-body p-3 d-flex flex-column">
                            <h6 class="fw-bold mb-1 text-dark text-truncate" :title="food.nombre">{{ food.nombre }}</h6>
                            <div class="small text-muted mb-2">
                                <i class="fas fa-fire me-1 text-warning"></i>{{ food.kcal }} kcal
                            </div>
                            
                            <div class="mt-auto d-flex justify-content-between align-items-center border-top pt-2">
                                <span class="fw-bold text-success">{{ formatCurrency(food.costo) }}</span>
                                <i class="fas fa-chevron-right text-muted small"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </main>
</template>

<style scoped>
.card-shadow {
    box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}
.card-hover:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 20px rgba(0,0,0,0.1) !important;
}
.bg-gradient-dark {
    background: linear-gradient(to top, rgba(0,0,0,0.7), transparent);
}
.object-fit-cover {
    object-fit: cover;
}
.tracking-wide {
    letter-spacing: 1px;
}
/* Scrollbar elegante para el carrusel horizontal */
.overflow-auto::-webkit-scrollbar {
    height: 6px;
}
.overflow-auto::-webkit-scrollbar-track {
    background: transparent;
}
.overflow-auto::-webkit-scrollbar-thumb {
    background: #e0e0e0;
    border-radius: 10px;
}
.overflow-auto::-webkit-scrollbar-thumb:hover {
    background: #bdbdbd;
}
</style>
