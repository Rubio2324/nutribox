<script setup>
import { ref, onMounted } from 'vue';

// Animación simple al hacer scroll (Intersection Observer)
onMounted(() => {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.animate-on-scroll').forEach((el) => {
    observer.observe(el);
  });
});
</script>

<template>
  <div class="landing-page">
    
    <header class="fixed-top p-3">
        <nav class="navbar navbar-expand-lg navbar-glass rounded-pill px-4 shadow-sm mx-auto" style="max-width: 1200px;">
            <router-link class="navbar-brand fw-bold fs-4 d-flex align-items-center" to="/">
                <span class="icon-box bg-success text-white rounded-circle me-2 d-flex align-items-center justify-content-center" style="width: 40px; height: 40px;">
                    <i class="fas fa-leaf"></i>
                </span>
                <span class="text-dark">NutriBox</span>
            </router-link>
            <div class="ms-auto d-flex gap-2">
                <router-link to="/login" class="btn btn-outline-dark rounded-pill px-4 fw-bold btn-sm d-none d-sm-block">Ingresar</router-link>
                <router-link to="/register" class="btn btn-primary-nb rounded-pill px-4 fw-bold btn-sm shadow-sm">¡Empieza Gratis!</router-link>
            </div>
        </nav>
    </header>

    <section class="hero-section d-flex align-items-center position-relative overflow-hidden">
        <div class="blob blob-1"></div>
        <div class="blob blob-2"></div>

        <div class="container position-relative z-1">
            <div class="row align-items-center min-vh-100 pt-5">
                
                <div class="col-lg-6 mb-5 mb-lg-0 text-center text-lg-start animate-up">
                    <h1 class="display-3 fw-bolder text-dark mb-3 lh-sm">
                        Nutrición inteligente para <span class="text-gradient">futuros brillantes</span>.
                    </h1>
                    <p class="lead text-muted mb-4 pe-lg-5">
                        Olvídate del estrés de cada mañana. Planifica, personaliza y asegura una alimentación balanceada para tus hijos con un par de clics.
                    </p>
                    
                    <div class="d-flex gap-3 justify-content-center justify-content-lg-start mb-4">
                        <router-link to="/register" class="btn btn-primary-nb btn-lg rounded-pill px-5 py-3 fw-bold shadow-lg hover-lift">
                            Crear Cuenta Gratis
                        </router-link>
                        <a href="#features" class="btn btn-white btn-lg rounded-pill px-4 py-3 fw-bold shadow-sm hover-lift d-none d-sm-inline-block">
                            <i class="fas fa-play-circle me-2 text-primary-nb"></i> Cómo funciona
                        </a>
                    </div>

                    <div class="d-flex flex-column align-items-center align-items-lg-start">
                        <div class="d-flex align-items-center gap-2 mb-3">
                            <div class="d-flex users-stack">
                                <img src="https://randomuser.me/api/portraits/women/44.jpg" class="rounded-circle border border-2 border-white" width="35">
                                <img src="https://randomuser.me/api/portraits/men/32.jpg" class="rounded-circle border border-2 border-white" width="35">
                                <img src="https://randomuser.me/api/portraits/women/68.jpg" class="rounded-circle border border-2 border-white" width="35">
                            </div>
                            <small class="text-muted fw-medium">+500 Familias confían en nosotros</small>
                        </div>
                        
                        <span class="badge bg-success-subtle text-success rounded-pill px-3 py-2 fw-bold border border-success-subtle fade-in-delay">
                            🚀 La #1 en Loncheras Escolares
                        </span>
                    </div>
                </div>

                <div class="col-lg-6 text-center animate-up delay-100">
                    <div class="hero-image-wrapper position-relative">
                         <img src="https://images.unsplash.com/photo-1512621776951-a57141f2eefd?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80" 
                              alt="Healthy Lunchbox" 
                              class="img-fluid rounded-5 shadow-xl position-relative z-2 main-img">
                         
                         <div class="floating-card card-1 bg-white p-3 rounded-4 shadow-lg d-flex align-items-center gap-3">
                             <div class="bg-orange-subtle p-2 rounded-circle text-warning"><i class="fas fa-fire"></i></div>
                             <div>
                                 <h6 class="mb-0 fw-bold">Balanceado</h6>
                                 <small class="text-muted">500 kcal</small>
                             </div>
                         </div>

                         <div class="floating-card card-2 bg-white p-3 rounded-4 shadow-lg d-flex align-items-center gap-3">
                             <div class="bg-success-subtle p-2 rounded-circle text-success"><i class="fas fa-check"></i></div>
                             <div>
                                 <h6 class="mb-0 fw-bold">Sin Alérgenos</h6>
                                 <small class="text-muted">100% Seguro</small>
                             </div>
                         </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section id="features" class="py-5 bg-white section-padding">
        <div class="container">
            <div class="text-center mb-5 animate-on-scroll">
                <h6 class="text-primary-nb fw-bold text-uppercase ls-1">¿Por qué NutriBox?</h6>
                <h2 class="fw-bold display-5">Todo lo que necesitas en una App</h2>
                <p class="text-muted mx-auto" style="max-width: 600px;">
                    Hemos diseñado cada función pensando en la salud de tus hijos y en tu tranquilidad como padre.
                </p>
            </div>

            <div class="row g-4">
                <div class="col-md-4 animate-on-scroll delay-100">
                    <div class="feature-card p-4 h-100 rounded-4 bg-light-subtle text-center position-relative overflow-hidden">
                        <div class="icon-circle bg-white shadow-sm text-primary-nb mb-4 mx-auto">
                            <i class="fas fa-apple-alt fa-2x"></i>
                        </div>
                        <h4 class="fw-bold mb-3">Nutrición Balanceada</h4>
                        <p class="text-muted">Cálculo automático de calorías y macros. Olvídate de contar, nosotros lo hacemos por ti.</p>
                    </div>
                </div>
                <div class="col-md-4 animate-on-scroll delay-200">
                    <div class="feature-card p-4 h-100 rounded-4 bg-light-subtle text-center position-relative overflow-hidden">
                        <div class="icon-circle bg-white shadow-sm text-danger mb-4 mx-auto">
                            <i class="fas fa-shield-alt fa-2x"></i>
                        </div>
                        <h4 class="fw-bold mb-3">Seguridad Total</h4>
                        <p class="text-muted">Sistema avanzado de detección de alérgenos. Bloqueamos automáticamente ingredientes peligrosos.</p>
                    </div>
                </div>
                <div class="col-md-4 animate-on-scroll delay-300">
                    <div class="feature-card p-4 h-100 rounded-4 bg-light-subtle text-center position-relative overflow-hidden">
                        <div class="icon-circle bg-white shadow-sm text-info mb-4 mx-auto">
                            <i class="fas fa-truck fa-2x"></i>
                        </div>
                        <h4 class="fw-bold mb-3">Logística Flexible</h4>
                        <p class="text-muted">Gestiona múltiples direcciones: casa, colegio o donde los abuelos. Tú decides dónde llega.</p>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section class="py-5 section-padding bg-light position-relative">
        <div class="container position-relative z-1">
            <div class="text-center mb-5 animate-on-scroll">
                <h2 class="fw-bold display-5">Elige tu Plan Ideal</h2>
                <p class="text-muted">Sin contratos forzosos. Cancela cuando quieras.</p>
            </div>

            <div class="row g-4 align-items-center justify-content-center">
                
                <div class="col-lg-4 col-md-6 animate-on-scroll delay-100">
                    <div class="card border-0 shadow-sm rounded-4 h-100 pricing-card">
                        <div class="card-body p-5 text-center">
                            <div class="mb-3 text-success"><i class="fas fa-leaf fa-3x"></i></div>
                            <h4 class="fw-bold">Básico</h4>
                            <p class="text-muted small">Para empezar a explorar</p>
                            <h2 class="fw-bold my-4">Gratis</h2>
                            <ul class="list-unstyled text-start small mb-4 d-grid gap-2">
                                <li><i class="fas fa-check text-success me-2"></i> Ver menús predeterminados</li>
                                <li><i class="fas fa-check text-success me-2"></i> Info nutricional básica</li>
                                <li class="text-muted"><i class="fas fa-times me-2"></i> Sin personalización</li>
                                <li class="text-muted"><i class="fas fa-times me-2"></i> Sin entregas</li>
                            </ul>
                            <router-link to="/register" class="btn btn-outline-success w-100 rounded-pill fw-bold">Empezar</router-link>
                        </div>
                    </div>
                </div>

                <div class="col-lg-4 col-md-6 animate-on-scroll delay-200">
                    <div class="card border-0 shadow-lg rounded-4 h-100 pricing-card transform-scale bg-dark text-white position-relative overflow-hidden">
                        <div class="position-absolute top-0 end-0 bg-warning text-dark fw-bold px-3 py-1 rounded-bottom-start small">
                            Más Popular
                        </div>
                        <div class="card-body p-5 text-center position-relative z-1">
                            <div class="mb-3 text-warning"><i class="fas fa-crown fa-4x"></i></div>
                            <h3 class="fw-bold text-gradient-gold">Premium</h3>
                            <p class="text-white-50 small">La experiencia completa</p>
                            <h2 class="fw-bold my-4 text-white">$35.000<span class="fs-6 fw-normal text-white-50">/mes</span></h2>
                            <ul class="list-unstyled text-start small mb-4 d-grid gap-2">
                                <li><i class="fas fa-check text-warning me-2"></i> <strong>Todo lo de Estándar</strong></li>
                                <li><i class="fas fa-check text-warning me-2"></i> <strong>3 Direcciones</strong> de entrega</li>
                                <li><i class="fas fa-check text-warning me-2"></i> Armado personalizado 100%</li>
                                <li><i class="fas fa-check text-warning me-2"></i> Estadísticas avanzadas</li>
                                <li><i class="fas fa-check text-warning me-2"></i> Control estricto de alergias</li>
                            </ul>
                            <router-link to="/register" class="btn btn-warning w-100 rounded-pill fw-bold text-dark shadow-md hover-glow">Lo Quiero</router-link>
                        </div>
                    </div>
                </div>

                <div class="col-lg-4 col-md-6 animate-on-scroll delay-300">
                    <div class="card border-0 shadow-sm rounded-4 h-100 pricing-card">
                        <div class="card-body p-5 text-center">
                            <div class="mb-3 text-info"><i class="fas fa-star fa-3x"></i></div>
                            <h4 class="fw-bold">Estándar</h4>
                            <p class="text-muted small">Para el día a día</p>
                            <h2 class="fw-bold my-4">$20.000<span class="fs-6 fw-normal text-muted">/mes</span></h2>
                            <ul class="list-unstyled text-start small mb-4 d-grid gap-2">
                                <li><i class="fas fa-check text-info me-2"></i> Pedir menús predeterminados</li>
                                <li><i class="fas fa-check text-info me-2"></i> 1 Dirección de entrega</li>
                                <li><i class="fas fa-check text-info me-2"></i> Estadísticas básicas</li>
                                <li class="text-muted"><i class="fas fa-times me-2"></i> Sin personalización completa</li>
                            </ul>
                            <router-link to="/register" class="btn btn-outline-info w-100 rounded-pill fw-bold">Seleccionar</router-link>
                        </div>
                    </div>
                </div>

            </div>
        </div>
    </section>

    <footer class="bg-dark text-white py-5">
        <div class="container">
            <div class="row g-4 mb-4">
                <div class="col-md-4">
                    <h5 class="fw-bold text-primary-nb mb-3">🍃 NutriBox</h5>
                    <p class="text-white-50 small">
                        Transformando la alimentación escolar, una lonchera a la vez. Salud, seguridad y sabor en cada entrega.
                    </p>
                </div>
                <div class="col-md-2">
                    <h6 class="fw-bold mb-3">Producto</h6>
                    <ul class="list-unstyled small text-white-50 d-grid gap-2">
                        <li><a href="#" class="text-white-50 text-decoration-none">Menús</a></li>
                        <li><a href="#" class="text-white-50 text-decoration-none">Precios</a></li>
                        <li><a href="#" class="text-white-50 text-decoration-none">Seguridad</a></li>
                    </ul>
                </div>
                <div class="col-md-2">
                     <h6 class="fw-bold mb-3">Compañía</h6>
                    <ul class="list-unstyled small text-white-50 d-grid gap-2">
                        <li><a href="#" class="text-white-50 text-decoration-none">Nosotros</a></li>
                        <li><a href="#" class="text-white-50 text-decoration-none">Contacto</a></li>
                    </ul>
                </div>
                <div class="col-md-4">
                    <h6 class="fw-bold mb-3">Suscríbete</h6>
                    <div class="input-group">
                        <input type="email" class="form-control border-0" placeholder="Tu correo">
                        <button class="btn btn-primary-nb"><i class="fas fa-paper-plane"></i></button>
                    </div>
                </div>
            </div>
            <div class="border-top border-secondary border-opacity-25 pt-4 text-center small text-white-50">
                &copy; 2025 NutriBox. Todos los derechos reservados.
            </div>
        </div>
    </footer>
  </div>
</template>

<style scoped>
/* --- GLOBAL --- */
.landing-page { font-family: 'Inter', sans-serif; overflow-x: hidden; }
.text-primary-nb { color: #4CAF50 !important; }
.bg-primary-nb { background-color: #4CAF50 !important; }
.btn-primary-nb { background-color: #4CAF50; border-color: #4CAF50; color: white; transition: all 0.3s ease; }
.btn-primary-nb:hover { background-color: #388E3C; transform: translateY(-2px); box-shadow: 0 10px 20px rgba(76, 175, 80, 0.3); }
.section-padding { padding-top: 80px; padding-bottom: 80px; }

/* --- NAVBAR GLASS --- */
.navbar-glass {
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.5);
    transition: all 0.3s ease;
}

/* --- HERO SECTION --- */
.hero-section { background-color: #fdfbfb; }
.text-gradient {
    background: linear-gradient(90deg, #4CAF50, #2196F3);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.main-img { transform: perspective(1000px) rotateY(-5deg) rotateX(2deg); transition: transform 0.5s ease; }
.hero-section:hover .main-img { transform: perspective(1000px) rotateY(0) rotateX(0); }

/* Blob Backgrounds */
.blob { position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.4; z-index: 0; }
.blob-1 { width: 500px; height: 500px; background: #4CAF50; top: -100px; left: -100px; animation: float 8s infinite ease-in-out; }
.blob-2 { width: 400px; height: 400px; background: #2196F3; bottom: -50px; right: -50px; animation: float 10s infinite ease-in-out reverse; }

@keyframes float { 0%, 100% { transform: translate(0, 0); } 50% { transform: translate(30px, 30px); } }

/* Tarjetas Flotantes Hero */
.floating-card { position: absolute; z-index: 3; animation: floatCard 4s ease-in-out infinite; max-width: 200px; }
.card-1 { top: 10%; left: -20px; }
.card-2 { bottom: 15%; right: -20px; animation-delay: 2s; }
@keyframes floatCard { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-10px); } }

.users-stack img { margin-right: -10px; transition: transform 0.2s; }
.users-stack img:hover { transform: translateY(-5px); z-index: 10; }

.fade-in-delay { animation: fadeIn 1s ease-out forwards; animation-delay: 0.5s; opacity: 0; }
@keyframes fadeIn { to { opacity: 1; } }

/* --- FEATURES --- */
.feature-card { transition: all 0.3s ease; border: 1px solid transparent; }
.feature-card:hover { background: white; box-shadow: 0 15px 30px rgba(0,0,0,0.05); border-color: #eee; transform: translateY(-5px); }
.icon-circle { width: 80px; height: 80px; border-radius: 50%; display: flex; align-items: center; justify-content: center; }

/* --- PRICING --- */
.pricing-card { transition: transform 0.3s ease; }
.pricing-card:hover { transform: translateY(-10px); }
.transform-scale { transform: scale(1.05); border: 2px solid #FFD700; z-index: 2; }
@media (max-width: 991px) { .transform-scale { transform: scale(1); margin-top: 20px; margin-bottom: 20px; } }
.text-gradient-gold { background: linear-gradient(90deg, #FFD700, #FFA500); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.hover-glow:hover { box-shadow: 0 0 20px rgba(255, 215, 0, 0.6); }

/* --- ANIMATIONS --- */
.animate-up { animation: fadeInUp 0.8s ease-out forwards; opacity: 0; transform: translateY(30px); }
.animate-on-scroll { opacity: 0; transform: translateY(30px); transition: all 0.6s ease-out; }
.animate-on-scroll.visible { opacity: 1; transform: translateY(0); }
.delay-100 { animation-delay: 0.1s; transition-delay: 0.1s; }
.delay-200 { animation-delay: 0.2s; transition-delay: 0.2s; }
.delay-300 { animation-delay: 0.3s; transition-delay: 0.3s; }

@keyframes fadeInUp { to { opacity: 1; transform: translateY(0); } }
</style>
