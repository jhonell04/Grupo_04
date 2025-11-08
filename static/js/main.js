// ========== VARIABLES GLOBALES ========== 
let currentSlideIndex = 0;
let slideInterval;
const totalSlides = 3;

// ========== SIDEBAR ==========
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('overlay');
    
    sidebar.classList.toggle('open');
    overlay.classList.toggle('active');
    
    // Prevenir scroll del body cuando el sidebar está abierto
    if (sidebar.classList.contains('open')) {
        document.body.style.overflow = 'hidden';
    } else {
        document.body.style.overflow = 'auto';
    }
}

// Cerrar sidebar al hacer clic en el overlay
document.getElementById('overlay').addEventListener('click', toggleSidebar);

// Cerrar sidebar con tecla Escape
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        const sidebar = document.getElementById('sidebar');
        if (sidebar.classList.contains('open')) {
            toggleSidebar();
        }
    }
});

// ========== CARRUSEL ==========
function showSlide(index) {
    const slides = document.querySelectorAll('.carousel-item');
    const dots = document.querySelectorAll('.dot');
    
    // Ocultar todas las slides
    slides.forEach(slide => {
        slide.classList.remove('active');
    });
    
    // Mostrar la slide actual
    if (slides[index]) {
        slides[index].classList.add('active');
    }
    
    // Actualizar dots
    dots.forEach((dot, i) => {
        dot.classList.toggle('active', i === index);
    });
    
    currentSlideIndex = index;
}

function nextSlide() {
    currentSlideIndex = (currentSlideIndex + 1) % totalSlides;
    showSlide(currentSlideIndex);
}

function prevSlide() {
    currentSlideIndex = (currentSlideIndex - 1 + totalSlides) % totalSlides;
    showSlide(currentSlideIndex);
}

function currentSlide(index) {
    currentSlideIndex = index - 1;
    showSlide(currentSlideIndex);
    resetSlideInterval();
}

function startSlideInterval() {
    slideInterval = setInterval(nextSlide, 5000);
}

function stopSlideInterval() {
    clearInterval(slideInterval);
}

function resetSlideInterval() {
    stopSlideInterval();
    startSlideInterval();
}

// ========== FUNCIONES DE NAVEGACIÓN ==========
function abrirDocumento(tipo) {
    if (tipo === 'AutoCAD') {
        // Para AutoCAD, ir al menú de selección
        window.location.href = '/autocad';
    } else if (tipo === 'Excel') {
        // Para Excel, no hacer nada aquí, se maneja con toggleExcelMenu
        return;
    } else {
        // Para otros documentos, abrir directamente
        const url = `/documentos/${tipo}`;
        window.open(url, '_blank');
    }
    
    // Cerrar sidebar después de un breve delay
    setTimeout(() => {
        toggleSidebar();
    }, 300);
}

// ========== FUNCIONES DE EXCEL ==========
function toggleExcelMenu(event) {
    event.stopPropagation();
    const submenu = document.getElementById('excelSubmenu');
    const excelCard = event.currentTarget;
    
    if (submenu.style.display === 'none' || submenu.style.display === '') {
        submenu.style.display = 'block';
        excelCard.classList.add('active');
    } else {
        submenu.style.display = 'none';
        excelCard.classList.remove('active');
    }
}

function descargarExcel(nombre, event) {
    event.stopPropagation();
    const url = `/descargar-excel/${encodeURIComponent(nombre)}`;
    // Abrir en una nueva pestaña del navegador
    window.open(url, '_blank');
}

function abrirPrograma(programa) {
    // Navegar a la página del programa
    window.location.href = `/${programa}`;
    
    // Cerrar sidebar
    toggleSidebar();
}

// ========== EFECTOS VISUALES ==========
function addHoverEffects() {
    // Efecto hover para resource cards
    const resourceCards = document.querySelectorAll('.resource-card');
    
    resourceCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(10px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0) scale(1)';
        });
    });
    
    // Efecto hover para botones
    const buttons = document.querySelectorAll('.menu-btn, .close-btn');
    
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
}

// ========== ANIMACIONES DE ENTRADA ==========
function addEntranceAnimations() {
    // Animación para hero card
    const heroCard = document.querySelector('.hero-card');
    if (heroCard) {
        heroCard.style.opacity = '0';
        heroCard.style.transform = 'translateY(50px)';
        
        setTimeout(() => {
            heroCard.style.transition = 'all 0.8s ease-out';
            heroCard.style.opacity = '1';
            heroCard.style.transform = 'translateY(0)';
        }, 200);
    }
    
    // Animación para resource cards (cuando se abre el sidebar)
    const resourceCards = document.querySelectorAll('.resource-card');
    resourceCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateX(-20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.6s ease-out';
            card.style.opacity = '1';
            card.style.transform = 'translateX(0)';
        }, 100 + (index * 100));
    });
}

// ========== THEME TOGGLE ==========
function initThemeToggle() {
    const themeToggle = document.querySelector('.theme-toggle');
    
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            // Aquí puedes implementar la lógica para cambiar temas
            console.log('Theme toggle clicked');
            // Por ahora solo mostramos un mensaje
            showNotification('Función de tema en desarrollo', 'info');
        });
    }
}

// ========== NOTIFICACIONES ==========
function showNotification(message, type = 'info') {
    // Crear elemento de notificación
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    // Estilos
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--card-bg);
        color: var(--text-primary);
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: var(--shadow);
        z-index: 10000;
        transform: translateX(400px);
        transition: transform 0.3s ease;
        border-left: 4px solid var(--accent);
    `;
    
    document.body.appendChild(notification);
    
    // Animar entrada
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Remover después de 3 segundos
    setTimeout(() => {
        notification.style.transform = 'translateX(400px)';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// ========== LOADING STATES ==========
function showLoading(element) {
    if (element) {
        element.style.opacity = '0.6';
        element.style.pointerEvents = 'none';
        
        // Agregar spinner si no existe
        if (!element.querySelector('.loading-spinner')) {
            const spinner = document.createElement('div');
            spinner.className = 'loading-spinner';
            spinner.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            spinner.style.cssText = `
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                font-size: 20px;
                color: var(--accent);
            `;
            element.style.position = 'relative';
            element.appendChild(spinner);
        }
    }
}

function hideLoading(element) {
    if (element) {
        element.style.opacity = '1';
        element.style.pointerEvents = 'auto';
        
        const spinner = element.querySelector('.loading-spinner');
        if (spinner) {
            spinner.remove();
        }
    }
}

// ========== RESPONSIVE HANDLERS ==========
function handleResize() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('overlay');
    
    // En móviles, cerrar sidebar automáticamente si la pantalla es muy pequeña
    if (window.innerWidth < 768) {
        if (sidebar.classList.contains('open')) {
            sidebar.classList.remove('open');
            overlay.classList.remove('active');
            document.body.style.overflow = 'auto';
        }
    }
}

// ========== INICIALIZACIÓN ==========
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Aplicación iniciada');
    
    // Inicializar carrusel
    showSlide(0);
    startSlideInterval();
    
    // Pausar carrusel al hacer hover
    const carousel = document.querySelector('.image-carousel');
    if (carousel) {
        carousel.addEventListener('mouseenter', stopSlideInterval);
        carousel.addEventListener('mouseleave', startSlideInterval);
    }
    
    // Inicializar efectos
    addHoverEffects();
    addEntranceAnimations();
    initThemeToggle();
    
    // Event listeners para responsive
    window.addEventListener('resize', handleResize);
    
    // Mostrar notificación de bienvenida
    setTimeout(() => {
        showNotification('¡Bienvenido a la Plataforma de Ergonomía!', 'success');
    }, 1000);
});

// ========== UTILIDADES ==========
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Aplicar debounce a resize handler
window.addEventListener('resize', debounce(handleResize, 250));

// ========== ERROR HANDLING ==========
window.addEventListener('error', function(e) {
    console.error('Error:', e.error);
    showNotification('Ha ocurrido un error inesperado', 'error');
});

// ========== PERFORMANCE MONITORING ==========
if ('performance' in window) {
    window.addEventListener('load', function() {
        const loadTime = performance.timing.loadEventEnd - performance.timing.navigationStart;
        console.log(`⚡ Página cargada en ${loadTime}ms`);
    });
}
