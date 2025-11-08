// ========== VARIABLES GLOBALES REBA ==========
let selectedFile = null;
let analysisData = null;

// ========== INICIALIZACIÓN ==========
document.addEventListener('DOMContentLoaded', function() {
    console.log('🔬 Módulo REBA iniciado');
    
    // Configurar drag and drop
    setupDragAndDrop();
    
    // Configurar input de archivo
    setupFileInput();
    
    // Mostrar notificación de bienvenida
    showNotification('Selecciona una imagen de perfil para comenzar el análisis REBA', 'info');
});

// ========== DRAG AND DROP ==========
function setupDragAndDrop() {
    const uploadArea = document.getElementById('uploadArea');
    
    // Prevenir comportamiento por defecto
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });
    
    // Efectos visuales
    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, highlight, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, unhighlight, false);
    });
    
    // Manejar archivos soltados
    uploadArea.addEventListener('drop', handleDrop, false);
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function highlight(e) {
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.style.borderColor = '#e74c3c';
    uploadArea.style.backgroundColor = 'rgba(231, 76, 60, 0.1)';
    uploadArea.style.transform = 'scale(1.02)';
}

function unhighlight(e) {
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.style.borderColor = 'rgba(255, 255, 255, 0.1)';
    uploadArea.style.backgroundColor = 'transparent';
    uploadArea.style.transform = 'scale(1)';
}

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
}

// ========== FILE INPUT ==========
function setupFileInput() {
    const fileInput = document.getElementById('imageInput');
    
    fileInput.addEventListener('change', function(e) {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

function handleFileSelect(file) {
    // Validar tipo de archivo
    if (!file.type.startsWith('image/')) {
        showNotification('Por favor selecciona un archivo de imagen válido', 'error');
        return;
    }
    
    // Validar tamaño (16MB)
    if (file.size > 16 * 1024 * 1024) {
        showNotification('El archivo es demasiado grande. Máximo 16MB', 'error');
        return;
    }
    
    selectedFile = file;
    showPreview(file);
    showNotification('Imagen seleccionada. Haz clic en "Analizar Postura" para continuar', 'success');
}

function showPreview(file) {
    const reader = new FileReader();
    
    reader.onload = function(e) {
        const previewImg = document.getElementById('previewImg');
        const uploadArea = document.getElementById('uploadArea');
        const previewContainer = document.getElementById('previewContainer');
        
        previewImg.src = e.target.result;
        uploadArea.style.display = 'none';
        previewContainer.style.display = 'block';
        
        // Animación de entrada
        previewContainer.style.opacity = '0';
        previewContainer.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            previewContainer.style.transition = 'all 0.5s ease';
            previewContainer.style.opacity = '1';
            previewContainer.style.transform = 'translateY(0)';
        }, 100);
    };
    
    reader.readAsDataURL(file);
}

function clearPreview() {
    const uploadArea = document.getElementById('uploadArea');
    const previewContainer = document.getElementById('previewContainer');
    const fileInput = document.getElementById('imageInput');
    
    uploadArea.style.display = 'block';
    previewContainer.style.display = 'none';
    fileInput.value = '';
    selectedFile = null;
    
    // Ocultar resultados si existen
    hideResults();
}

// ========== ANÁLISIS DE IMAGEN ==========
async function analyzeImage() {
    if (!selectedFile) {
        showNotification('Por favor selecciona una imagen primero', 'error');
        return;
    }
    
    // Mostrar loading
    showLoading();
    
    try {
        // Crear FormData
        const formData = new FormData();
        formData.append('imagen', selectedFile);
        
        // Enviar petición
        const response = await fetch('/procesar-reba', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            analysisData = data;
            showResults(data);
            showNotification('Análisis completado exitosamente', 'success');
        } else {
            throw new Error(data.error || 'Error desconocido');
        }
        
    } catch (error) {
        console.error('Error en análisis:', error);
        showError(error.message);
    } finally {
        hideLoading();
    }
}

function showLoading() {
    const loadingSection = document.getElementById('loadingSection');
    const previewContainer = document.getElementById('previewContainer');
    
    previewContainer.style.display = 'none';
    loadingSection.style.display = 'block';
    
    // Animación de entrada
    loadingSection.style.opacity = '0';
    setTimeout(() => {
        loadingSection.style.transition = 'opacity 0.5s ease';
        loadingSection.style.opacity = '1';
    }, 100);
}

function hideLoading() {
    const loadingSection = document.getElementById('loadingSection');
    loadingSection.style.display = 'none';
}

function showResults(data) {
    const resultsSection = document.getElementById('resultsSection');
    const previewContainer = document.getElementById('previewContainer');
    
    // Actualizar datos
    updateScoreSummary(data);
    updateResultsTable(data.segmentos);
    updateAIAnalysis(data.analisis_ia);
    updateRecommendations(data);
    
    // Mostrar sección
    previewContainer.style.display = 'none';
    resultsSection.style.display = 'block';
    
    // Scroll suave a resultados
    setTimeout(() => {
        resultsSection.scrollIntoView({ 
            behavior: 'smooth',
            block: 'start'
        });
    }, 500);
}

function updateScoreSummary(data) {
    document.getElementById('finalScore').textContent = data.puntuacion_final;
    document.getElementById('scoreLevel').textContent = data.nivel_accion;
    document.getElementById('scoreA').textContent = data.score_A;
    document.getElementById('scoreB').textContent = data.score_B;
    document.getElementById('scoreCarga').textContent = data.score_carga || '-';
    document.getElementById('scoreActividad').textContent = data.score_actividad || '-';
    
    // Color según el nivel de riesgo REBA
    const scoreCard = document.querySelector('.score-card');
    const scoreNumber = document.getElementById('finalScore');
    
    if (data.puntuacion_final <= 1) {
        scoreCard.style.background = 'linear-gradient(135deg, #27ae60 0%, #2ecc71 100%)';
    } else if (data.puntuacion_final <= 3) {
        scoreCard.style.background = 'linear-gradient(135deg, #f39c12 0%, #e67e22 100%)';
    } else if (data.puntuacion_final <= 6) {
        scoreCard.style.background = 'linear-gradient(135deg, #e67e22 0%, #d35400 100%)';
    } else if (data.puntuacion_final <= 9) {
        scoreCard.style.background = 'linear-gradient(135deg, #e74c3c 0%, #c0392b 100%)';
    } else {
        scoreCard.style.background = 'linear-gradient(135deg, #8e44ad 0%, #9b59b6 100%)';
    }
}

function updateResultsTable(segmentos) {
    const tbody = document.getElementById('resultsTableBody');
    tbody.innerHTML = '';
    
    segmentos.forEach(segmento => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${segmento.nombre}</td>
            <td>${segmento.angulo}</td>
            <td>${segmento.puntuacion}</td>
            <td>${segmento.comentarios || '-'}</td>
        `;
        tbody.appendChild(row);
    });
    
    // Agregar filas de grupos
    const groupARow = document.createElement('tr');
    groupARow.className = 'group-row';
    groupARow.innerHTML = `
        <td><strong>➡ Grupo A (Tronco, Cuello, Piernas)</strong></td>
        <td>-</td>
        <td><strong>${analysisData.score_A}</strong></td>
        <td>-</td>
    `;
    tbody.appendChild(groupARow);
    
    const groupBRow = document.createElement('tr');
    groupBRow.className = 'group-row';
    groupBRow.innerHTML = `
        <td><strong>➡ Grupo B (Brazos, Antebrazos, Muñecas)</strong></td>
        <td>-</td>
        <td><strong>${analysisData.score_B}</strong></td>
        <td>-</td>
    `;
    tbody.appendChild(groupBRow);
    
    const finalRow = document.createElement('tr');
    finalRow.className = 'final-row';
    finalRow.innerHTML = `
        <td><strong>✅ Puntuación Final REBA</strong></td>
        <td>-</td>
        <td><strong style="color: #e74c3c; font-size: 18px;">${analysisData.puntuacion_final}</strong></td>
        <td><strong>${analysisData.nivel_accion}</strong></td>
    `;
    tbody.appendChild(finalRow);
}

function updateAIAnalysis(analisis) {
    const analysisText = document.getElementById('analysisText');
    analysisText.textContent = analisis;
}

function updateRecommendations(data) {
    const recommendationsContent = document.getElementById('recommendationsContent');
    
    // Generar recomendaciones específicas para REBA
    let recommendations = '';
    
    if (data.puntuacion_final <= 1) {
        recommendations = '✅ Riesgo muy bajo. La postura es excelente y no requiere cambios inmediatos.';
    } else if (data.puntuacion_final <= 3) {
        recommendations = '⚠️ Riesgo bajo. Considera ajustes menores en la posición de trabajo y pausas regulares.';
    } else if (data.puntuacion_final <= 6) {
        recommendations = '🔶 Riesgo medio. Se requieren cambios en el puesto de trabajo y pausas más frecuentes.';
    } else if (data.puntuacion_final <= 9) {
        recommendations = '🚨 Riesgo alto. Se necesitan cambios inmediatos en el puesto de trabajo y posible evaluación médica.';
    } else {
        recommendations = '🚨 Riesgo muy alto. Se requieren cambios urgentes y evaluación médica inmediata.';
    }
    
    recommendationsContent.innerHTML = `
        <div class="recommendation-item">
            <i class="fas fa-lightbulb"></i>
            <p>${recommendations}</p>
        </div>
    `;
}

function showError(message) {
    const errorSection = document.getElementById('errorSection');
    const errorMessage = document.getElementById('errorMessage');
    
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
    
    // Scroll a error
    errorSection.scrollIntoView({ behavior: 'smooth' });
}

function hideResults() {
    const resultsSection = document.getElementById('resultsSection');
    const errorSection = document.getElementById('errorSection');
    
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';
}

function resetAnalysis() {
    clearPreview();
    hideResults();
    showNotification('Análisis reiniciado. Selecciona una nueva imagen', 'info');
}

// ========== MODAL DE AYUDA ==========
function showHelp() {
    const modal = document.getElementById('helpModal');
    modal.classList.add('show');
    modal.style.display = 'flex';
}

function closeHelp() {
    const modal = document.getElementById('helpModal');
    modal.classList.remove('show');
    setTimeout(() => {
        modal.style.display = 'none';
    }, 300);
}

// Cerrar modal al hacer clic fuera
document.getElementById('helpModal').addEventListener('click', function(e) {
    if (e.target === this) {
        closeHelp();
    }
});

// ========== UTILIDADES ==========
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// ========== VALIDACIONES ==========
function validateImage(file) {
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
    const maxSize = 16 * 1024 * 1024; // 16MB
    
    if (!validTypes.includes(file.type)) {
        throw new Error('Tipo de archivo no válido. Solo se permiten JPG, JPEG y PNG.');
    }
    
    if (file.size > maxSize) {
        throw new Error('El archivo es demasiado grande. Máximo 16MB.');
    }
    
    return true;
}

// ========== ANIMACIONES ==========
function animateScoreUpdate(element, newValue) {
    element.style.transform = 'scale(1.2)';
    element.style.color = '#e74c3c';
    
    setTimeout(() => {
        element.style.transform = 'scale(1)';
        element.style.color = 'inherit';
    }, 300);
}

// ========== EXPORTAR RESULTADOS ==========
function exportResults() {
    if (!analysisData) {
        showNotification('No hay resultados para exportar', 'error');
        return;
    }
    
    const data = {
        fecha: new Date().toLocaleString(),
        metodo: 'REBA',
        puntuacion_final: analysisData.puntuacion_final,
        nivel_accion: analysisData.nivel_accion,
        score_A: analysisData.score_A,
        score_B: analysisData.score_B,
        score_carga: analysisData.score_carga,
        score_actividad: analysisData.score_actividad,
        segmentos: analysisData.segmentos,
        analisis_ia: analysisData.analisis_ia
    };
    
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `analisis_reba_${Date.now()}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showNotification('Resultados exportados exitosamente', 'success');
}
