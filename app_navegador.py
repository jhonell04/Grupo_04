from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from werkzeug.utils import secure_filename
import os
import cv2
import mediapipe as mp
import numpy as np
import google.generativeai as genai
from PIL import Image
import base64
import io

# ========== CONFIGURACIÓN ==========
app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Obtener ruta base del script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Crear directorio de uploads si no existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)
os.makedirs('static/images', exist_ok=True)
os.makedirs('templates', exist_ok=True)

# ========== CONFIGURACIÓN GEMINI ==========
genai.configure(api_key="AIzaSyBKo27EHA0GHU_eQAjePDgpZVF5h0wAEXA")

# ========== RUTAS DE DOCUMENTOS ==========
DOCUMENTOS = {
    'PLAN DE CONTINGENCIA': os.path.join(SCRIPT_DIR, 'documentos', 'PLAN DE CONTINGENCIA.docx'),
    'PEST': os.path.join(SCRIPT_DIR, 'documentos', 'PETS.docx'),
    'Excel': 'archivos/documentos/SST_F_32_IPER.xlsx',
    'AutoCAD': 'archivos/documentos/PLANO BASE.dwg',
}

# Archivos AutoCAD adicionales
AUTOCAD_FILES = [
    ('CAMILLAS Y BOTIQUINES', 'CAMILLAS Y BOTIQUINES.dwg'),
    ('MAPA DE RIESGO', 'MAPA DE RIESGO.dwg'),
    ('PLANO DE EVACUACION', 'PLANO DE EVACUACION.dwg'),
    ('PLANO DE EXTINTORES', 'PLANO DE EXTINTORES.dwg'),
    ('PLANO DE UBICACION', 'PLANO DE UBICACION.dwg'),
]

ARCHIVOS_AUTOCAD = {
    nombre: os.path.join(SCRIPT_DIR, 'documentos', archivo)
    for nombre, archivo in AUTOCAD_FILES
}

# Archivos Excel disponibles
ARCHIVOS_EXCEL = {
    'CALCULO DE EXTINTORES': os.path.join(SCRIPT_DIR, 'documentos', 'CALCULO DE EXTINTORES.xlsx'),
    'DIAMANTE': os.path.join(SCRIPT_DIR, 'documentos', 'DIAMANTE.xlsx'),
    'IPERC': os.path.join(SCRIPT_DIR, 'documentos', 'IPERC.xlsx'),
    'ITR': os.path.join(SCRIPT_DIR, 'documentos', 'ITR.xlsx'),
    'MESERI': os.path.join(SCRIPT_DIR, 'documentos', 'MESERI.xlsx'),
    'MATRIZ WILLIAM FINE': os.path.join(SCRIPT_DIR, 'documentos', 'Matriz William Fine.xlsx'),
    'INDECI': os.path.join(SCRIPT_DIR, 'documentos', 'INDECI.xlsx'),
    'BOWTIE': os.path.join(SCRIPT_DIR, 'documentos', 'BOWTIE.xlsx'),
    'MÉTODO REBA': os.path.join(SCRIPT_DIR, 'documentos', 'metodo reba.xlsx'),
    'OWAS': os.path.join(SCRIPT_DIR, 'documentos', 'OWAS.xlsx'),
}

# ========== FUNCIONES RULA ==========
# ==========================================
# MÉTODO RULA - FUNCIONES AUXILIARES
# ==========================================
def calculate_angle(a, b, c):
    """ Calcula el ángulo entre tres puntos (a-b-c). """
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    if angle > 180.0:
        angle = 360 - angle
    return angle

def nivel_accion(score_final):
    if score_final <= 2:
        return "Nivel 1 – Postura aceptable"
    elif score_final <= 4:
        return "Nivel 2 – Puede requerir investigación"
    elif score_final <= 6:
        return "Nivel 3 – Cambios necesarios pronto"
    else:
        return "Nivel 4 – Cambios urgentes"

def rula_score(brazo, antebrazo, muneca, cuello, tronco, piernas):
    """ Calcula los scores RULA de Grupo A, Grupo B y el final. """
    score_A = max(brazo, antebrazo, muneca)   # Grupo A
    score_B = max(cuello, tronco, piernas)   # Grupo B
    score_C = max(score_A, score_B)          # Final (C)
    return score_A, score_B, score_C, nivel_accion(score_C)

# ========== RUTAS PRINCIPALES ==========
@app.route('/')
def index():
    return render_template('index.html', archivos_excel=ARCHIVOS_EXCEL)

@app.route('/rula')
def rula():
    return render_template('rula.html')

@app.route('/reba')
def reba():
    return render_template('reba.html')

@app.route('/plan-contingencia')
def plan_contingencia():
    return render_template('plan_contingencia.html')

# ========== RUTAS DE DOCUMENTOS ==========
@app.route('/documentos/<tipo>')
def abrir_documento(tipo):
    if tipo == 'Excel':
        # Redirigir al menú de Excel
        return redirect(url_for('menu_excel'))
    elif tipo == 'AutoCAD':
        # Redirigir al menú de AutoCAD
        return redirect(url_for('menu_autocad'))
    elif tipo in DOCUMENTOS:
        file_path = DOCUMENTOS[tipo]
        if isinstance(file_path, str) and file_path.startswith('http'):
            return redirect(file_path)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
    return "Documento no encontrado", 404

@app.route('/autocad')
def menu_autocad():
    """Muestra el menú de selección de archivos AutoCAD"""
    return render_template('autocad_menu.html', archivos=ARCHIVOS_AUTOCAD)

@app.route('/descargar-autocad/<nombre>')
def descargar_autocad(nombre):
    """Descarga un archivo AutoCAD específico"""
    if nombre in ARCHIVOS_AUTOCAD:
        file_path = ARCHIVOS_AUTOCAD[nombre]
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True, download_name=f"{nombre}.dwg")
    return "Archivo AutoCAD no encontrado", 404

@app.route('/excel')
def menu_excel():
    """Muestra el menú de selección de archivos Excel"""
    return render_template('excel_menu.html', archivos=ARCHIVOS_EXCEL)

@app.route('/descargar-excel/<nombre>')
def descargar_excel(nombre):
    """Permite abrir un archivo Excel, local o remoto"""
    if nombre in ARCHIVOS_EXCEL:
        ruta = ARCHIVOS_EXCEL[nombre]
        if ruta.startswith('http'):
            return redirect(ruta)
        if os.path.exists(ruta):
            return send_file(ruta, as_attachment=True, download_name=f"{nombre}.xlsx")
    return "Archivo Excel no encontrado", 404

# ========== RUTAS DE ANÁLISIS ==========
# ==========================================
# MÉTODO RULA - RUTA DE PROCESAMIENTO
# ==========================================
@app.route('/procesar-rula', methods=['POST'])
def procesar_rula():
    try:
        if 'imagen' not in request.files:
            return jsonify({'error': 'No se seleccionó ninguna imagen'}), 400
        
        file = request.files['imagen']
        if file.filename == '':
            return jsonify({'error': 'No se seleccionó ninguna imagen'}), 400
        
        if file:
            # Guardar archivo temporalmente
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Procesar imagen con MediaPipe
            image = cv2.imread(filepath)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            mp_pose = mp.solutions.pose
            
            with mp_pose.Pose(static_image_mode=True) as pose:
                results = pose.process(image_rgb)
                
                if results.pose_landmarks:
                    landmarks = results.pose_landmarks.landmark
                    height, width, _ = image.shape
                    
                    def pt(idx): 
                        return int(landmarks[idx].x * width), int(landmarks[idx].y * height)
                    
                    # Usamos lado derecho
                    s, e, w, h, ear = (mp_pose.PoseLandmark.RIGHT_SHOULDER, 
                                     mp_pose.PoseLandmark.RIGHT_ELBOW, 
                                     mp_pose.PoseLandmark.RIGHT_WRIST, 
                                     mp_pose.PoseLandmark.RIGHT_HIP, 
                                     mp_pose.PoseLandmark.RIGHT_EAR)
                    
                    ps, pe, pw, ph, pear = pt(s), pt(e), pt(w), pt(h), pt(ear)
                    
                    # Calcular ángulos
                    ang_tronco = int(calculate_angle(ps, ph, [ph[0], ph[1] - 100]))
                    ang_cuello = int(calculate_angle(ps, pear, ph))
                    ang_antebrazo = int(calculate_angle(ps, pe, pw))
                    ang_brazo = int(calculate_angle(ph, ps, pe))
                    ang_muneca = int(calculate_angle(pe, pw, [pw[0]+40, pw[1]]))
                    piernas = 1
                    
                    # Puntuaciones parciales
                    p_brazo = min(max(1, round(ang_brazo/20)), 6)
                    p_antebrazo = 1 if 60 < ang_antebrazo < 100 else 2
                    p_muneca = min(max(1, round(abs(ang_muneca)/15)), 4)
                    p_cuello = min(max(1, round(ang_cuello/10)), 6)
                    p_tronco = min(max(1, round(ang_tronco/20)), 6)
                    p_piernas = piernas
                    
                    # Puntuación oficial RULA
                    score_A, score_B, score_C, nivel = rula_score(p_brazo, p_antebrazo, p_muneca, p_cuello, p_tronco, p_piernas)
                    
                    # Preparar datos para la tabla
                    segmentos = [
                        {'nombre': 'Brazo', 'angulo': ang_brazo, 'puntuacion': p_brazo, 'comentarios': ''},
                        {'nombre': 'Antebrazo', 'angulo': ang_antebrazo, 'puntuacion': p_antebrazo, 'comentarios': ''},
                        {'nombre': 'Muñeca', 'angulo': ang_muneca, 'puntuacion': p_muneca, 'comentarios': ''},
                        {'nombre': 'Cuello', 'angulo': ang_cuello, 'puntuacion': p_cuello, 'comentarios': ''},
                        {'nombre': 'Tronco', 'angulo': ang_tronco, 'puntuacion': p_tronco, 'comentarios': ''},
                        {'nombre': 'Piernas', 'angulo': '-', 'puntuacion': p_piernas, 'comentarios': 'Estables'},
                    ]
                    
                    # Análisis con Gemini
                    prompt = f"""
                    Eres un especialista en ergonomía.
                    Resultados RULA:
                    - Grupo A: {score_A}
                    - Grupo B: {score_B}
                    - Puntuación Final: {score_C}
                    - Nivel de Acción: {nivel}
                    
                    Explica:
                    1. Qué significa esta puntuación en términos de riesgo postural.
                    2. Cuál segmento probablemente esté más comprometido.
                    3. Da recomendaciones para mejorar la postura.
                    """
                    
                    try:
                        model = genai.GenerativeModel('gemini-2.5-flash-lite')
                        response = model.generate_content(prompt)
                        analisis_ia = response.text
                    except Exception as e:
                        analisis_ia = f"Error al generar análisis con IA: {str(e)}"
                    
                    # Convertir imagen a base64 para mostrar en el resultado
                    img_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                    img_buffer = io.BytesIO()
                    img_pil.save(img_buffer, format='JPEG')
                    img_str = base64.b64encode(img_buffer.getvalue()).decode()
                    
                    # Limpiar archivo temporal
                    os.remove(filepath)
                    
                    return jsonify({
                        'success': True,
                        'puntuacion_final': score_C,
                        'nivel_accion': nivel,
                        'score_A': score_A,
                        'score_B': score_B,
                        'segmentos': segmentos,
                        'analisis_ia': analisis_ia,
                        'imagen_base64': img_str
                    })
                else:
                    return jsonify({'error': 'No se pudo detectar la postura en la imagen'}), 400
                    
    except Exception as e:
        return jsonify({'error': f'Error al procesar la imagen: {str(e)}'}), 500

# ==========================================
# FIN DEL MÉTODO RULA
# ==========================================

# ========== FUNCIONES REBA ==========
# ==========================================
# MÉTODO REBA - FUNCIONES AUXILIARES
# ==========================================
def reba_nivel_accion(score_final):
    if score_final <= 1:
        return "Riesgo muy bajo"
    elif score_final <= 3:
        return "Riesgo bajo"
    elif score_final <= 6:
        return "Riesgo medio"
    elif score_final <= 9:
        return "Riesgo alto"
    else:
        return "Riesgo muy alto"

def reba_score(tronco, cuello, piernas, brazo, antebrazo, muneca, carga=0, actividad=0):
    """ Calcula los scores REBA """
    # Grupo A: Tronco, Cuello, Piernas
    score_A = max(tronco, cuello, piernas)
    
    # Grupo B: Brazo, Antebrazo, Muñeca
    score_B = max(brazo, antebrazo, muneca)
    
    # Score C: Combinación de A y B
    score_C = score_A + score_B
    
    # Ajustes por carga y actividad
    score_final = score_C + carga + actividad
    
    return score_A, score_B, score_C, score_final, reba_nivel_accion(score_final)

# ==========================================
# MÉTODO REBA - RUTA DE PROCESAMIENTO
# ==========================================
@app.route('/procesar-reba', methods=['POST'])
def procesar_reba():
    try:
        if 'imagen' not in request.files:
            return jsonify({'error': 'No se seleccionó ninguna imagen'}), 400
        
        file = request.files['imagen']
        if file.filename == '':
            return jsonify({'error': 'No se seleccionó ninguna imagen'}), 400
        
        if file:
            # Guardar archivo temporalmente
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Procesar imagen con MediaPipe
            image = cv2.imread(filepath)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            mp_pose = mp.solutions.pose
            
            with mp_pose.Pose(static_image_mode=True) as pose:
                results = pose.process(image_rgb)
                
                if results.pose_landmarks:
                    landmarks = results.pose_landmarks.landmark
                    height, width, _ = image.shape
                    
                    def pt(idx): 
                        return int(landmarks[idx].x * width), int(landmarks[idx].y * height)
                    
                    # Usamos lado derecho
                    s, e, w, h, ear, ankle = (mp_pose.PoseLandmark.RIGHT_SHOULDER, 
                                            mp_pose.PoseLandmark.RIGHT_ELBOW, 
                                            mp_pose.PoseLandmark.RIGHT_WRIST, 
                                            mp_pose.PoseLandmark.RIGHT_HIP, 
                                            mp_pose.PoseLandmark.RIGHT_EAR,
                                            mp_pose.PoseLandmark.RIGHT_ANKLE)
                    
                    ps, pe, pw, ph, pear, pankle = pt(s), pt(e), pt(w), pt(h), pt(ear), pt(ankle)
                    
                    # Calcular ángulos
                    ang_tronco = int(calculate_angle(ps, ph, [ph[0], ph[1] - 100]))
                    ang_cuello = int(calculate_angle(ps, pear, ph))
                    ang_brazo = int(calculate_angle(ph, ps, pe))
                    ang_antebrazo = int(calculate_angle(ps, pe, pw))
                    ang_muneca = int(calculate_angle(pe, pw, [pw[0]+40, pw[1]]))
                    ang_piernas = int(calculate_angle(ph, pankle, [pankle[0], pankle[1] + 100]))
                    
                    # Puntuaciones parciales REBA
                    p_tronco = min(max(1, round(ang_tronco/20)), 6)
                    p_cuello = min(max(1, round(ang_cuello/10)), 6)
                    p_piernas = min(max(1, round(ang_piernas/30)), 4)
                    p_brazo = min(max(1, round(ang_brazo/20)), 6)
                    p_antebrazo = 1 if 60 < ang_antebrazo < 100 else 2
                    p_muneca = min(max(1, round(abs(ang_muneca)/15)), 4)
                    
                    # Factores adicionales (simplificados)
                    carga = 0  # Sin carga
                    actividad = 0  # Postura estática
                    
                    # Puntuación oficial REBA
                    score_A, score_B, score_C, score_final, nivel = reba_score(
                        p_tronco, p_cuello, p_piernas, p_brazo, p_antebrazo, p_muneca, carga, actividad
                    )
                    
                    # Preparar datos para la tabla
                    segmentos = [
                        {'nombre': 'Tronco', 'angulo': ang_tronco, 'puntuacion': p_tronco, 'comentarios': ''},
                        {'nombre': 'Cuello', 'angulo': ang_cuello, 'puntuacion': p_cuello, 'comentarios': ''},
                        {'nombre': 'Piernas', 'angulo': ang_piernas, 'puntuacion': p_piernas, 'comentarios': ''},
                        {'nombre': 'Brazo', 'angulo': ang_brazo, 'puntuacion': p_brazo, 'comentarios': ''},
                        {'nombre': 'Antebrazo', 'angulo': ang_antebrazo, 'puntuacion': p_antebrazo, 'comentarios': ''},
                        {'nombre': 'Muñeca', 'angulo': ang_muneca, 'puntuacion': p_muneca, 'comentarios': ''},
                    ]
                    
                    # Análisis con Gemini
                    prompt = f"""
                    Eres un especialista en ergonomía.
                    Resultados REBA:
                    - Grupo A (Tronco, Cuello, Piernas): {score_A}
                    - Grupo B (Brazos, Antebrazos, Muñecas): {score_B}
                    - Score C (Combinación): {score_C}
                    - Puntuación Final: {score_final}
                    - Nivel de Riesgo: {nivel}
                    
                    Explica:
                    1. Qué significa esta puntuación en términos de riesgo postural general.
                    2. Cuáles segmentos están más comprometidos.
                    3. Da recomendaciones específicas para mejorar la postura.
                    4. Menciona la importancia de evaluar todo el cuerpo en REBA vs RULA.
                    """
                    
                    try:
                        model = genai.GenerativeModel('gemini-2.5-flash-lite')
                        response = model.generate_content(prompt)
                        analisis_ia = response.text
                    except Exception as e:
                        analisis_ia = f"Error al generar análisis con IA: {str(e)}"
                    
                    # Convertir imagen a base64 para mostrar en el resultado
                    img_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                    img_buffer = io.BytesIO()
                    img_pil.save(img_buffer, format='JPEG')
                    img_str = base64.b64encode(img_buffer.getvalue()).decode()
                    
                    # Limpiar archivo temporal
                    os.remove(filepath)
                    
                    return jsonify({
                        'success': True,
                        'puntuacion_final': score_final,
                        'nivel_accion': nivel,
                        'score_A': score_A,
                        'score_B': score_B,
                        'score_carga': carga,
                        'score_actividad': actividad,
                        'segmentos': segmentos,
                        'analisis_ia': analisis_ia,
                        'imagen_base64': img_str
                    })
                else:
                    return jsonify({'error': 'No se pudo detectar la postura en la imagen'}), 400
                    
    except Exception as e:
        return jsonify({'error': f'Error al procesar la imagen: {str(e)}'}), 500

# ==========================================
# FIN DEL MÉTODO REBA
# ==========================================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
