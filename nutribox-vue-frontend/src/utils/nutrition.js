export function getCalorieGoal(birthDate) {
    if (!birthDate) return 500; // Valor por defecto si no hay fecha
    
    const hoy = new Date();
    const nacimiento = new Date(birthDate);
    let edad = hoy.getFullYear() - nacimiento.getFullYear();
    const mes = hoy.getMonth() - nacimiento.getMonth();
    if (mes < 0 || (mes === 0 && hoy.getDate() < nacimiento.getDate())) {
        edad--;
    }
    
    // Lógica basada en requerimiento diario promedio (aprox 30-35% para almuerzo/lonchera fuerte)
    // Preescolar (2-5 años): ~1200 dia -> ~400 lonchera
    if (edad <= 5) return 400;
    
    // Escolar (6-10 años): ~1600 dia -> ~550 lonchera
    if (edad <= 10) return 550;
    
    // Adolescente (11+ años): ~2000+ dia -> ~700 lonchera
    return 700;
}
