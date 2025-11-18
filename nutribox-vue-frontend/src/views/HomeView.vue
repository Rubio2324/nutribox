<template>
  <div>
    <header class="bg-white shadow-sm sticky-top">
        <div class="container-fluid"> 
            <nav class="navbar navbar-expand-lg px-3">
                <router-link class="navbar-brand text-primary-nb fw-bold fs-4" to="/">🍃 NutriBox</router-link>
                <div class="d-flex ms-auto">
                    <router-link to="/login" class="btn btn-outline-primary me-2">Iniciar Sesión</router-link>
                    <router-link to="/register" class="btn btn-primary-nb">Registrarse</router-link>
                </div>
            </nav>
        </div>
    </header>
    <section class="py-5 text-center bg-white border-bottom">
        <div class="container">
            <h1 class="display-4 fw-bold mb-3 text-dark">🍃 Loncheras Escolares Nutritivas</h1>
            <p class="lead text-muted mb-4">Planifica, personaliza y entrega loncheras saludables para tus hijos</p>
            <router-link to="/register" class="btn btn-primary-nb btn-lg">Comenzar Gratis</router-link>
        </div>
    </section>

    <section class="py-5">
        <div class="container">
            <h2 class="text-center mb-5 fw-bold">¿Por qué elegir NutriBox?</h2>
            <div class="row row-cols-1 row-cols-md-3 g-4">
                <div class="col">
                    <div class="card p-4 text-center card-shadow h-100">
                        <div class="text-primary-nb mb-3" style="font-size: 3rem;"><i class="fas fa-apple-alt"></i></div>
                        <h3 class="h5 fw-bold">Nutrición Balanceada</h3>
                        <p class="text-muted">Información nutricional detallada de cada lonchera.</p>
                    </div>
                </div>
                <div class="col">
                    <div class="card p-4 text-center card-shadow h-100">
                        <div class="text-primary-nb mb-3" style="font-size: 3rem;"><i class="fas fa-shield-alt"></i></div>
                        <h3 class="h5 fw-bold">Restricciones Alimentarias</h3>
                        <p class="text-muted">Gestiona alergias y preferencias de tus hijos.</p>
                    </div>
                </div>
                <div class="col">
                    <div class="card p-4 text-center card-shadow h-100">
                        <div class="text-primary-nb mb-3" style="font-size: 3rem;"><i class="fas fa-truck"></i></div>
                        <h3 class="h5 fw-bold">Entrega a Domicilio</h3>
                        <p class="text-muted">Configura múltiples direcciones de entrega.</p>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section class="py-5 bg-white">
        <div class="container">
            <h2 class="text-center mb-5 fw-bold">Planes y Membresías</h2>
            
            <div class="row row-cols-1 row-cols-md-3 g-4">
                <div class="col">
                    <div class="card text-center p-4 h-100 card-shadow border-secondary border-2">
                        <h3 class="h4 fw-bold">Básico (Gratuito)</h3>
                        <ul class="list-unstyled text-start my-4">
                            <li><i class="fas fa-check text-success me-2"></i> Visualización de menús</li>
                            <li><i class="fas fa-check text-success me-2"></i> Información nutricional</li>
                            <li><i class="fas fa-times text-danger me-2"></i> Loncheras personalizadas</li>
                            <li><i class="fas fa-times text-danger me-2"></i> Múltiples direcciones</li>
                        </ul>
                        <router-link to="/register" class="btn btn-outline-primary mt-auto w-100">Comenzar</router-link>
                    </div>
                </div>
                <div class="col">
                    <div class="card text-center p-4 h-100 card-shadow border-primary-nb border-2">
                        <h3 class="h4 fw-bold">Estándar</h3>
                        <ul class="list-unstyled text-start my-4">
                            <li><i class="fas fa-check text-success me-2"></i> Todo del Básico</li>
                            <li><i class="fas fa-check text-success me-2"></i> Agregar menús predet.</li>
                            <li><i class="fas fa-check text-success me-2"></i> 1 dirección de entrega</li>
                            <li><i class="fas fa-check text-success me-2"></i> Estadísticas básicas</li>
                        </ul>
                        <router-link to="/register" class="btn btn-primary-nb mt-auto w-100">Seleccionar</router-link>
                    </div>
                </div>
                <div class="col">
                    <div class="card text-center p-4 h-100 card-shadow border-warning border-2">
                        <h3 class="h4 fw-bold">Premium</h3>
                        <ul class="list-unstyled text-start my-4">
                            <li><i class="fas fa-check text-success me-2"></i> Todo del Estándar</li>
                            <li><i class="fas fa-check text-success me-2"></i> Loncheras personalizadas</li>
                            <li><i class="fas fa-check text-success me-2"></i> Hasta 3 direcciones</li>
                            <li><i class="fas fa-check text-success me-2"></i> Estadísticas avanzadas</li>
                        </ul>
                        <router-link to="/register" class="btn btn-warning mt-auto w-100 text-dark">Seleccionar</router-link>
                    </div>
                </div>
            </div>

        </div>
    </section>

    <footer class="bg-dark text-white py-4 mt-5">
        <div class="container text-center">
            <p class="mb-1">&copy; 2025 NutriBox. Todos los derechos reservados.</p>
        </div>
    </footer>
  </div>
</template>

<style scoped>
/* Estilos para el landing page */
.card-shadow {
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}
.border-primary-nb {
  border-color: var(--primary) !important;
}
/* Añadido para que los nuevos bordes funcionen */
.border-secondary {
  border-color: #6c757d !important;
}
.border-warning {
  border-color: #ffc107 !important;
}
</style>
