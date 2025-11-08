// ========== PLAN DE CONTINGENCIA JAVASCRIPT ==========

// ========== INICIALIZACIÓN ==========
document.addEventListener('DOMContentLoaded', function() {
    console.log('📋 Módulo Plan de Contingencia iniciado');
    
    // Inicializar navegación
    initializeNavigation();
    
    // Inicializar elementos desplegables
    initializeExpandableItems();
    
    // Mostrar notificación de bienvenida
    showNotification('Explora el Plan de Contingencia contra Incendios', 'info');
});

// ========== NAVEGACIÓN ==========
function initializeNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    const contentSections = document.querySelectorAll('.content-section');
    
    navItems.forEach((item, index) => {
        item.addEventListener('click', function() {
            // Remover clase active de todos los items
            navItems.forEach(nav => nav.classList.remove('active'));
            
            // Agregar clase active al item clickeado
            this.classList.add('active');
            
            // Ocultar todas las secciones
            contentSections.forEach(section => section.classList.remove('active'));
            
            // Mostrar la sección correspondiente
            const sectionId = this.getAttribute('onclick').match(/'([^']+)'/)[1];
            const targetSection = document.getElementById(sectionId);
            if (targetSection) {
                targetSection.classList.add('active');
                
                // Scroll suave a la sección
                setTimeout(() => {
                    targetSection.scrollIntoView({ 
                        behavior: 'smooth',
                        block: 'start'
                    });
                }, 100);
            }
        });
    });
}

function showSection(sectionId) {
    const navItems = document.querySelectorAll('.nav-item');
    const contentSections = document.querySelectorAll('.content-section');
    
    // Remover clase active de todos los items
    navItems.forEach(nav => nav.classList.remove('active'));
    
    // Agregar clase active al item correspondiente
    const targetNav = document.querySelector(`[onclick*="${sectionId}"]`);
    if (targetNav) {
        targetNav.classList.add('active');
    }
    
    // Ocultar todas las secciones
    contentSections.forEach(section => section.classList.remove('active'));
    
    // Mostrar la sección objetivo
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.classList.add('active');
    }
}

// ========== ELEMENTOS DESPLEGABLES ==========
function initializeExpandableItems() {
    // Configurar elementos desplegables del índice
    const desplegables = document.querySelectorAll('.desplegable');
    desplegables.forEach(item => {
        item.addEventListener('click', function(e) {
            e.stopPropagation();
            toggleSubmenu(this);
        });
    });
    
    // Configurar elementos de presentación
    const presentationItems = document.querySelectorAll('.presentation-item');
    presentationItems.forEach(item => {
        const h3 = item.querySelector('h3');
        if (h3) {
            h3.addEventListener('click', function() {
                toggleContent(item);
            });
        }
    });
    
    // Configurar elementos de empresa
    const empresaItems = document.querySelectorAll('.empresa-item');
    empresaItems.forEach(item => {
        const h3 = item.querySelector('h3');
        if (h3) {
            h3.addEventListener('click', function() {
                toggleContent(item);
            });
        }
    });
}

function toggleSubmenu(element) {
    const submenu = element.querySelector('.subindice');
    if (submenu) {
        element.classList.toggle('open');
        
        // Animación suave
        if (element.classList.contains('open')) {
            submenu.style.maxHeight = submenu.scrollHeight + 'px';
        } else {
            submenu.style.maxHeight = '0px';
        }
    }
}

function toggleContent(element) {
    const content = element.querySelector('.content');
    if (content) {
        element.classList.toggle('open');
        
        // Animación suave
        if (element.classList.contains('open')) {
            content.style.maxHeight = content.scrollHeight + 'px';
            content.style.display = 'block';
        } else {
            content.style.maxHeight = '0px';
            setTimeout(() => {
                if (!element.classList.contains('open')) {
                    content.style.display = 'none';
                }
            }, 300);
        }
    }
}

// ========== FUNCIONES DE DESCARGA ==========
function downloadPlan() {
    // Simular descarga del PDF
    showNotification('Iniciando descarga del Plan de Contingencia...', 'info');
    
    // Crear enlace de descarga
    const link = document.createElement('a');
    link.href = '/documentos/PDF';
    link.download = 'Plan_de_Contingencia_UNMSM.pdf';
    link.target = '_blank';
    
    // Simular click
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    // Mostrar notificación de éxito
    setTimeout(() => {
        showNotification('Descarga iniciada exitosamente', 'success');
    }, 1000);
}

// ========== FUNCIONES DE NAVEGACIÓN RÁPIDA ==========
function scrollToTop() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

function scrollToSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        section.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

// ========== FUNCIONES DE BÚSQUEDA ==========
function searchInPlan(query) {
    if (!query.trim()) {
        showNotification('Ingresa un término de búsqueda', 'warning');
        return;
    }
    
    const sections = document.querySelectorAll('.content-section');
    let foundResults = 0;
    
    sections.forEach(section => {
        const content = section.textContent.toLowerCase();
        const queryLower = query.toLowerCase();
        
        if (content.includes(queryLower)) {
            // Resaltar resultados
            highlightText(section, query);
            foundResults++;
        }
    });
    
    if (foundResults > 0) {
        showNotification(`Se encontraron ${foundResults} resultados para "${query}"`, 'success');
    } else {
        showNotification(`No se encontraron resultados para "${query}"`, 'warning');
    }
}

function highlightText(element, query) {
    const walker = document.createTreeWalker(
        element,
        NodeFilter.SHOW_TEXT,
        null,
        false
    );
    
    const textNodes = [];
    let node;
    
    while (node = walker.nextNode()) {
        textNodes.push(node);
    }
    
    textNodes.forEach(textNode => {
        const text = textNode.textContent;
        const regex = new RegExp(`(${query})`, 'gi');
        
        if (regex.test(text)) {
            const highlightedText = text.replace(regex, '<mark class="search-highlight">$1</mark>');
            const wrapper = document.createElement('div');
            wrapper.innerHTML = highlightedText;
            
            textNode.parentNode.replaceChild(wrapper, textNode);
        }
    });
}

function clearHighlights() {
    const highlights = document.querySelectorAll('.search-highlight');
    highlights.forEach(highlight => {
        const parent = highlight.parentNode;
        parent.replaceChild(document.createTextNode(highlight.textContent), highlight);
        parent.normalize();
    });
}

// ========== FUNCIONES DE IMPRESIÓN ==========
function printPlan() {
    // Crear ventana de impresión
    const printWindow = window.open('', '_blank');
    const content = document.querySelector('.content-sections').innerHTML;
    
    printWindow.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
            <title>Plan de Contingencia - UNMSM</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                h1, h2, h3 { color: #333; }
                .content-section { display: block !important; }
                .nav-item, .plan-navigation { display: none; }
                .desplegable { cursor: default; }
                .subindice { display: block !important; }
                .content { display: block !important; }
            </style>
        </head>
        <body>
            <h1>Plan de Contingencia contra Incendios</h1>
            <h2>Universidad Nacional Mayor de San Marcos</h2>
            ${content}
        </body>
        </html>
    `);
    
    printWindow.document.close();
    printWindow.print();
}

// ========== FUNCIONES DE COMPARTIR ==========
function sharePlan() {
    if (navigator.share) {
        navigator.share({
            title: 'Plan de Contingencia - UNMSM',
            text: 'Explora el Plan de Contingencia contra Incendios de la UNMSM',
            url: window.location.href
        }).then(() => {
            showNotification('Plan compartido exitosamente', 'success');
        }).catch((error) => {
            console.error('Error al compartir:', error);
            showNotification('Error al compartir el plan', 'error');
        });
    } else {
        // Fallback: copiar URL al portapapeles
        navigator.clipboard.writeText(window.location.href).then(() => {
            showNotification('URL copiada al portapapeles', 'success');
        }).catch(() => {
            showNotification('No se pudo copiar la URL', 'error');
        });
    }
}

// ========== FUNCIONES DE ACCESIBILIDAD ==========
function toggleHighContrast() {
    document.body.classList.toggle('high-contrast');
    
    const isEnabled = document.body.classList.contains('high-contrast');
    showNotification(
        isEnabled ? 'Alto contraste activado' : 'Alto contraste desactivado',
        'info'
    );
}

function increaseFontSize() {
    const currentSize = parseFloat(getComputedStyle(document.body).fontSize);
    const newSize = Math.min(currentSize + 2, 20);
    document.body.style.fontSize = newSize + 'px';
    
    showNotification(`Tamaño de fuente aumentado a ${newSize}px`, 'info');
}

function decreaseFontSize() {
    const currentSize = parseFloat(getComputedStyle(document.body).fontSize);
    const newSize = Math.max(currentSize - 2, 12);
    document.body.style.fontSize = newSize + 'px';
    
    showNotification(`Tamaño de fuente reducido a ${newSize}px`, 'info');
}

// ========== FUNCIONES DE ESTADÍSTICAS ==========
function showPlanStats() {
    const sections = document.querySelectorAll('.content-section');
    const totalWords = Array.from(sections).reduce((total, section) => {
        return total + section.textContent.split(/\s+/).length;
    }, 0);
    
    const totalLinks = document.querySelectorAll('a').length;
    const totalImages = document.querySelectorAll('img').length;
    
    const stats = `
        <div class="stats-modal">
            <h3>Estadísticas del Plan</h3>
            <div class="stat-item">
                <span class="stat-label">Secciones:</span>
                <span class="stat-value">${sections.length}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Palabras totales:</span>
                <span class="stat-value">${totalWords.toLocaleString()}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Enlaces:</span>
                <span class="stat-value">${totalLinks}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Imágenes:</span>
                <span class="stat-value">${totalImages}</span>
            </div>
        </div>
    `;
    
    showModal('Estadísticas del Plan', stats);
}

// ========== FUNCIONES DE MODAL ==========
function showModal(title, content) {
    const modal = document.createElement('div');
    modal.className = 'modal show';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>${title}</h3>
                <button class="close-modal" onclick="closeModal(this)">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="modal-body">
                ${content}
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    // Cerrar modal al hacer clic fuera
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            closeModal(modal.querySelector('.close-modal'));
        }
    });
}

function closeModal(button) {
    const modal = button.closest('.modal');
    modal.classList.remove('show');
    setTimeout(() => {
        modal.remove();
    }, 300);
}

// ========== FUNCIONES DE NAVEGACIÓN POR TECLADO ==========
document.addEventListener('keydown', function(e) {
    // Navegación con flechas
    if (e.altKey) {
        switch(e.key) {
            case 'ArrowLeft':
                e.preventDefault();
                navigateToPreviousSection();
                break;
            case 'ArrowRight':
                e.preventDefault();
                navigateToNextSection();
                break;
            case 'h':
                e.preventDefault();
                showHelp();
                break;
            case 's':
                e.preventDefault();
                const query = prompt('Ingresa el término de búsqueda:');
                if (query) searchInPlan(query);
                break;
        }
    }
});

function navigateToPreviousSection() {
    const activeNav = document.querySelector('.nav-item.active');
    const prevNav = activeNav.previousElementSibling;
    
    if (prevNav) {
        prevNav.click();
    }
}

function navigateToNextSection() {
    const activeNav = document.querySelector('.nav-item.active');
    const nextNav = activeNav.nextElementSibling;
    
    if (nextNav) {
        nextNav.click();
    }
}

// ========== FUNCIONES DE AYUDA ==========
function showHelp() {
    const helpContent = `
        <div class="help-content">
            <h4>Atajos de Teclado:</h4>
            <ul>
                <li><kbd>Alt + ←</kbd> - Sección anterior</li>
                <li><kbd>Alt + →</kbd> - Sección siguiente</li>
                <li><kbd>Alt + H</kbd> - Mostrar ayuda</li>
                <li><kbd>Alt + S</kbd> - Buscar en el plan</li>
            </ul>
            
            <h4>Navegación:</h4>
            <ul>
                <li>Usa los botones de navegación para cambiar entre secciones</li>
                <li>Haz clic en los elementos desplegables para expandir contenido</li>
                <li>Los enlaces se abren en nueva pestaña</li>
            </ul>
            
            <h4>Funciones:</h4>
            <ul>
                <li>Descarga el PDF completo del plan</li>
                <li>Busca contenido específico</li>
                <li>Imprime el plan</li>
                <li>Comparte el enlace</li>
            </ul>
        </div>
    `;
    
    showModal('Ayuda - Plan de Contingencia', helpContent);
}

// ========== FUNCIONES DE UTILIDAD ==========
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

// Aplicar debounce a funciones que lo necesiten
const debouncedSearch = debounce(searchInPlan, 300);

// ========== INICIALIZACIÓN DE EVENTOS ==========
window.addEventListener('load', function() {
    // Mostrar notificación de carga completa
    setTimeout(() => {
        showNotification('Plan de Contingencia cargado completamente', 'success');
    }, 1000);
});

// ========== FUNCIONES DE EXPORTACIÓN ==========
function exportToPDF() {
    showNotification('Función de exportación a PDF en desarrollo', 'info');
}

function exportToWord() {
    showNotification('Función de exportación a Word en desarrollo', 'info');
}
