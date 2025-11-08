import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
from PIL import Image, ImageTk
import os
import threading
import google.generativeai as genai
import mediapipe as mp
import cv2
import numpy as np
from ttkbootstrap import Style, Button

# ========== OBTENER RUTA BASE DEL SCRIPT ==========
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# ========== CONFIGURACIÓN DE ESTILO ==========
DARK_BG = '#222'
WHITE = '#fff'
GRAY = '#bbb'
ACCENT = '#7fffd4'
BLUE = '#00ced1'

# ========== CONFIGURACIÓN GEMINI ==========
genai.configure(api_key="AIzaSyBKo27EHA0GHU_eQAjePDgpZVF5h0wAEXA")

# ========== RUTAS DE DOCUMENTOS ==========
DOCUMENTOS = {
    'PLAN DE CONTINGENCIA': os.path.join(SCRIPT_DIR, 'documentos', 'PLAN DE CONTINGENCIA.docx'),
    'PEST': os.path.join(SCRIPT_DIR, 'documentos', 'PETS.docx'),
    'Excel': os.path.join(SCRIPT_DIR, 'archivos', 'documentos', 'SST_F_32_IPER.xlsx'),
    'AutoCAD': os.path.join(SCRIPT_DIR, 'archivos', 'documentos', 'PLANO BASE.dwg'),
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
    'INDECI': os.path.join(SCRIPT_DIR, 'documentos', 'INDECII.xlsx'),
    'BOWTIE': os.path.join(SCRIPT_DIR, 'documentos', 'BOWTIE.xlsx'),
    'MÉTODO REBA': os.path.join(SCRIPT_DIR, 'documentos', 'metodo reba.xlsx'),
    'OWAS': os.path.join(SCRIPT_DIR, 'documentos', 'OWAS.xlsx'),
}
IMAGENES_CARRUSEL = [
    os.path.join(SCRIPT_DIR, 'static', 'images', 'facultad.png'),
    os.path.join(SCRIPT_DIR, 'static', 'images', 'empresa.jpg'),
    os.path.join(SCRIPT_DIR, 'static', 'images', 'plan.jpg'),
]

# ===============================
# FUNCIONES DE ÁNGULOS PARA RULA
# ===============================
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

# ===============================
# TABLAS RULA (simplificadas)
# ===============================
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

# ===============================
# TABLAS REBA (simplificadas)
# ===============================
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

# ========== VENTANA PRINCIPAL ==========
root = tk.Tk()
root.title('Plataforma Ergonomía - UNMSM')
root.geometry('1300x750')
root.configure(bg='#1a1a2e')
root.resizable(True, True)

# ========== MENÚ HAMBURGUESA ==========
menu_frame = tk.Frame(root, bg='#16213e', width=320)
menu_frame.place(relx=0, rely=0, relwidth=0.25, relheight=1, anchor='nw', x=-320)
menu_visible = False

def toggle_menu():
    global menu_visible
    if not menu_visible:
        # Ajustar el carrusel cuando se abre el menú (moverlo más a la derecha)
        carrusel_frame.place(relx=0.525, rely=0.55, anchor='center', relwidth=0.45, relheight=0.8)
        menu_frame.place(relx=0, rely=0, relwidth=0.25, relheight=1, anchor='nw', x=0)
        menu_visible = True
        # Asegurar que el botón esté siempre visible por encima del menú
        menu_btn.lift()
    else:
        # Restaurar el carrusel cuando se cierra el menú
        carrusel_frame.place(relx=0.35, rely=0.55, anchor='center', relwidth=0.5, relheight=0.8)
        menu_frame.place(relx=0, rely=0, relwidth=0.25, relheight=1, anchor='nw', x=-320)
        menu_visible = False
        # Asegurar que el botón esté siempre visible
        menu_btn.lift()

# El botón debe estar en un nivel superior (lift) para que siempre esté visible
menu_btn = tk.Button(root, text='≡\nMenú', font=('Segoe UI', 12, 'bold'), bg='#00d4aa', fg='#16213e',
                     activebackground='#00bfa5', activeforeground='#16213e', bd=1, relief='raised', command=toggle_menu)
menu_btn.place(relx=0.015, rely=0.027, width=90, height=60)
menu_btn.lift()  # Asegurar que el botón esté por encima del menú

# Título principal
main_title = tk.Label(root, text='MP Outsourcing Logistics', font=('Segoe UI', 22, 'bold'), bg='#1a1a2e', fg='#ffffff')
main_title.place(relx=0.5, rely=0.05, anchor='n')

# ========== CONTENIDO DEL MENÚ ==========
def abrir_documento(tipo):
    if tipo == 'AutoCAD':
        # Mostrar menú de selección para archivos AutoCAD
        mostrar_menu_autocad()
    elif tipo == 'Excel':
        # Mostrar menú de selección para archivos Excel
        mostrar_menu_excel()
    else:
        path = DOCUMENTOS.get(tipo)
        if path and os.path.exists(path):
            os.startfile(path)
        else:
            messagebox.showerror('Error', f'No se encontró el archivo {tipo}')

def mostrar_menu_excel():
    """Muestra un menú para seleccionar archivos Excel"""
    win_excel = tk.Toplevel(root)
    win_excel.title('Archivos Excel Disponibles')
    win_excel.geometry('500x600')
    win_excel.configure(bg='#1a1a2e')
    win_excel.transient(root)
    win_excel.grab_set()
    
    # Centrar la ventana
    win_excel.geometry("+%d+%d" % (root.winfo_rootx() + 400, root.winfo_rooty() + 200))
    
    # Título
    title = tk.Label(win_excel, text="📊 Archivos Excel Disponibles", 
                     font=("Segoe UI", 20, "bold"), bg='#1a1a2e', fg='#ffffff')
    title.pack(pady=20)
    
    subtitle = tk.Label(win_excel, text="Selecciona el archivo que deseas abrir:", 
                        font=("Segoe UI", 12), bg='#1a1a2e', fg='#bdc3c7')
    subtitle.pack(pady=(0, 15))
    
    # Canvas con scrollbar para los botones
    canvas_frame = tk.Frame(win_excel, bg='#1a1a2e')
    canvas_frame.pack(pady=10, padx=30, fill='both', expand=True)

    canvas = tk.Canvas(canvas_frame, bg='#1a1a2e', highlightthickness=0)
    scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    buttons_frame = tk.Frame(canvas, bg='#1a1a2e')
    canvas.create_window((0, 0), window=buttons_frame, anchor="nw")

    def actualizar_scrollregion(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    buttons_frame.bind("<Configure>", actualizar_scrollregion)

    def on_mousewheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    def abrir_archivo_excel(nombre, ruta):
        """Abre el archivo Excel seleccionado"""
        if os.path.exists(ruta):
            try:
                # Abrir el archivo con la aplicación predeterminada
                os.startfile(ruta)
                # Mostrar mensaje y luego restaurar el grab para mantener la ventana abierta
                messagebox.showinfo('Éxito', f'Archivo {nombre} abierto correctamente', parent=win_excel)
                # Restaurar el grab_set para mantener la ventana modal y abierta
                win_excel.grab_set()
                win_excel.focus_force()
                win_excel.lift()
            except Exception as e:
                messagebox.showerror('Error', f'No se pudo abrir el archivo: {str(e)}', parent=win_excel)
                win_excel.grab_set()
                win_excel.focus_force()
                win_excel.lift()
        else:
            messagebox.showerror('Error', f'El archivo {nombre} no existe en la ruta especificada', parent=win_excel)
            win_excel.grab_set()
            win_excel.focus_force()
            win_excel.lift()
    
    # Crear botones para cada archivo Excel
    for nombre, ruta in ARCHIVOS_EXCEL.items():
        btn = tk.Button(buttons_frame, 
                       text=f"📊 {nombre}", 
                       font=('Segoe UI', 14, 'bold'),
                       bg='#00d4aa', 
                       fg='#1a1a2e',
                       activebackground='#00ced1',
                       activeforeground='#1a1a2e',
                       relief='raised',
                       bd=2,
                       command=lambda n=nombre, r=ruta: abrir_archivo_excel(n, r))
        btn.pack(fill='x', pady=6, ipady=8)
    
    # Botón de cerrar
    close_btn = tk.Button(win_excel, 
                         text="Cerrar", 
                         font=('Segoe UI', 12),
                         bg='#16213e', 
                         fg='#ffffff',
                         activebackground='#00d4aa',
                         activeforeground='#1a1a2e',
                         command=win_excel.destroy)
    close_btn.pack(pady=10, ipady=6, ipadx=20)
    
    # Función para cerrar con ESC
    def on_closing():
        win_excel.grab_release()
        win_excel.destroy()
    
    win_excel.protocol("WM_DELETE_WINDOW", on_closing)

def mostrar_menu_autocad():
    """Muestra un menú para seleccionar archivos AutoCAD"""
    win_autocad = tk.Toplevel(root)
    win_autocad.title('Archivos AutoCAD Disponibles')
    win_autocad.geometry('500x400')
    win_autocad.configure(bg='#1a1a2e')
    win_autocad.transient(root)
    win_autocad.grab_set()
    
    # Centrar la ventana
    win_autocad.geometry("+%d+%d" % (root.winfo_rootx() + 400, root.winfo_rooty() + 200))
    
    # Título
    title = tk.Label(win_autocad, text="📐 Archivos AutoCAD Disponibles", 
                     font=("Segoe UI", 20, "bold"), bg='#1a1a2e', fg='#ffffff')
    title.pack(pady=20)
    
    subtitle = tk.Label(win_autocad, text="Selecciona el archivo que deseas descargar:", 
                        font=("Segoe UI", 12), bg='#1a1a2e', fg='#bdc3c7')
    subtitle.pack(pady=(0, 20))
    
    # Canvas con scrollbar para los botones
    canvas_frame = tk.Frame(win_autocad, bg='#1a1a2e')
    canvas_frame.pack(pady=20, padx=30, fill='both', expand=True)

    canvas = tk.Canvas(canvas_frame, bg='#1a1a2e', highlightthickness=0)
    scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    buttons_frame = tk.Frame(canvas, bg='#1a1a2e')
    canvas.create_window((0, 0), window=buttons_frame, anchor="nw")

    def actualizar_scroll_autocad(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    buttons_frame.bind("<Configure>", actualizar_scroll_autocad)

    def on_mousewheel_autocad(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    canvas.bind_all("<MouseWheel>", on_mousewheel_autocad)
    
    def descargar_archivo(nombre, ruta):
        """Descarga el archivo AutoCAD seleccionado"""
        if os.path.exists(ruta):
            try:
                # Abrir el archivo con la aplicación predeterminada
                os.startfile(ruta)
                messagebox.showinfo('Éxito', f'Archivo {nombre} abierto correctamente')
                win_autocad.destroy()
            except Exception as e:
                messagebox.showerror('Error', f'No se pudo abrir el archivo: {str(e)}')
        else:
            messagebox.showerror('Error', f'El archivo {nombre} no existe en la ruta especificada')
    
    # Crear botones para cada archivo AutoCAD
    for nombre, ruta in ARCHIVOS_AUTOCAD.items():
        btn = tk.Button(buttons_frame, 
                       text=f"📐 {nombre}", 
                       font=('Segoe UI', 14, 'bold'),
                       bg='#00d4aa', 
                       fg='#1a1a2e',
                       activebackground='#00ced1',
                       activeforeground='#1a1a2e',
                       relief='raised',
                       bd=2,
                       command=lambda n=nombre, r=ruta: descargar_archivo(n, r))
        btn.pack(fill='x', pady=8, ipady=10)
    
    # Botón de cerrar
    close_btn = tk.Button(win_autocad, 
                         text="Cerrar", 
                         font=('Segoe UI', 12),
                         bg='#16213e', 
                         fg='#ffffff',
                         activebackground='#00d4aa',
                         activeforeground='#1a1a2e',
                         command=win_autocad.destroy)
    close_btn.pack(pady=20, ipady=8, ipadx=20)
    
    # Función para cerrar con ESC
    def on_closing():
        canvas.unbind_all("<MouseWheel>")
        win_autocad.grab_release()
        win_autocad.destroy()
    
    win_autocad.protocol("WM_DELETE_WINDOW", on_closing)

def abrir_rula():
    """Abre la ventana del método RULA con análisis de imagen"""
    # Asegurar que la ventana principal mantenga su configuración
    root.configure(bg='#1a1a2e')
    
    win = tk.Toplevel(root)
    win.title('Método RULA')
    win.geometry('950x950')
    win.configure(bg='#1a1a2e')
    win.transient(root)  # Hacer la ventana dependiente pero no afectar la principal
    win.grab_set()  # Hacer la ventana modal

    # Canvas con scrollbar
    main_canvas = tk.Canvas(win, bg='#1a1a2e', highlightthickness=0)
    main_scrollbar = tk.Scrollbar(win, orient="vertical", command=main_canvas.yview)
    main_canvas.configure(yscrollcommand=main_scrollbar.set)
    main_scrollbar.pack(side="right", fill="y")
    main_canvas.pack(side="left", fill="both", expand=True)

    main_frame = tk.Frame(main_canvas, bg='#1a1a2e')
    main_canvas.create_window((0, 0), window=main_frame, anchor="nw")

    def update_scroll():
        win.update_idletasks()
        main_canvas.configure(scrollregion=main_canvas.bbox("all"))
    
    def on_mousewheel(event):
        try:
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        except:
            pass  # Ignorar errores si el canvas ya no existe
    
    main_frame.bind("<Configure>", lambda e: update_scroll())
    main_canvas.bind("<MouseWheel>", on_mousewheel)
    
    # Limpiar bindings cuando se cierre la ventana
    def on_closing():
        try:
            main_canvas.unbind("<MouseWheel>")
        except:
            pass
        win.grab_release()  # Liberar el grab
        win.destroy()
        # Asegurar que la ventana principal mantenga su configuración
        root.configure(bg='#1a1a2e')
        root.update()
    
    win.protocol("WM_DELETE_WINDOW", on_closing)

    # Título
    title = tk.Label(main_frame, text="📸 Análisis Ergonómico con RULA", font=("Segoe UI", 28, "bold"), bg='#1a1a2e', fg='#ffffff')
    title.pack(pady=(30, 5))
    subtitle = tk.Label(main_frame, text="Envía una imagen de perfil (jpg o png)", font=("Segoe UI", 14), bg='#1a1a2e', fg='#bdc3c7')
    subtitle.pack(pady=(0, 20))

    # Frame de upload
    frame_upload = tk.Frame(main_frame, bg='#1a1a2e', bd=0)
    frame_upload.pack(pady=10)

    # Preview de imagen
    preview_frame = tk.Frame(main_frame, bg='#1a1a2e')
    preview_frame.pack(pady=20)
    preview_title = tk.Label(preview_frame, text="📷 Vista Previa de la Imagen", font=("Segoe UI", 16, "bold"), bg='#1a1a2e', fg='#ffffff')
    preview_title.pack()
    preview_img = tk.Label(preview_frame, bg='#1a1a2e')
    preview_img.pack(pady=10)

    # Label de proceso
    process_label = tk.Label(main_frame, text="", font=("Segoe UI", 13), bg='#1a1a2e', fg='#00d4aa', relief="groove", bd=2)
    process_label.pack(pady=10, fill="x", padx=80)

    # Frame de resultados
    results_frame = tk.Frame(main_frame, bg='#1a1a2e')
    results_frame.pack(pady=20, fill="x", expand=True)
    results_title = tk.Label(results_frame, text="📊 Resultados Detallados RULA", font=("Segoe UI", 16, "bold"), bg='#1a1a2e', fg='#ffffff')
    results_title.pack(pady=(0, 10))

    # Tabla de resultados
    columns = ("Segmento", "Ángulo (°)", "Puntuación", "Comentarios")
    results_table = ttk.Treeview(results_frame, columns=columns, show="headings", height=10)
    for col in columns:
        results_table.heading(col, text=col)
        results_table.column(col, width=180, anchor="center")
    results_table.pack(fill="x", padx=20)
    update_scroll()

    # Frame de análisis
    analysis_frame = tk.Frame(main_frame, bg='#1a1a2e')
    analysis_frame.pack(pady=20, fill="both", expand=True)
    analysis_title = tk.Label(analysis_frame, text="🧠 Análisis Descriptivo", font=("Segoe UI", 16, "bold"), bg='#1a1a2e', fg='#00d4aa')
    analysis_title.pack(anchor="center", padx=10)
    analysis_text = scrolledtext.ScrolledText(analysis_frame, font=("Consolas", 12), bg="#16213e", fg='#ffffff', height=12, wrap="word", relief="groove", bd=2)
    analysis_text.pack(fill="both", expand=True, padx=10, pady=10)
    analysis_text.insert(tk.END, "Aquí aparecerá el análisis descriptivo generado por IA...")
    analysis_text.config(state="disabled")

    def load_image(file_path):
        """Carga y procesa la imagen para análisis RULA"""
        img = Image.open(file_path)
        img.thumbnail((250, 250))
        img_tk = ImageTk.PhotoImage(img)
        preview_img.config(image=img_tk)
        preview_img.image = img_tk

        # Procesamiento con mediapipe
        image = cv2.imread(file_path)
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

                # Cálculo de ángulos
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

                # Limpiar y rellenar tabla
                for row in results_table.get_children():
                    results_table.delete(row)

                results_table.insert("", "end", values=("Brazo", ang_brazo, p_brazo, ""))
                results_table.insert("", "end", values=("Antebrazo", ang_antebrazo, p_antebrazo, ""))
                results_table.insert("", "end", values=("Muñeca", ang_muneca, p_muneca, ""))
                results_table.insert("", "end", values=("Cuello", ang_cuello, p_cuello, ""))
                results_table.insert("", "end", values=("Tronco", ang_tronco, p_tronco, ""))
                results_table.insert("", "end", values=("Piernas", "-", p_piernas, "Estables"))
                results_table.insert("", "end", values=("➡ Grupo A (Brazo+Antebrazo+Muñeca)", "-", score_A, ""))
                results_table.insert("", "end", values=("➡ Grupo B (Cuello+Tronco+Piernas)", "-", score_B, ""))
                results_table.insert("", "end", values=("✅ Puntuación Final (C)", "-", score_C, nivel))
                update_scroll()

                process_label.config(text=f"Puntuación Final RULA: {score_C} | {nivel}")

                # Explicación con Gemini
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
                model = genai.GenerativeModel('gemini-2.5-flash-lite')
                response = model.generate_content(prompt)
                analysis_text.config(state="normal")
                analysis_text.delete(1.0, tk.END)
                analysis_text.insert(tk.END, response.text)
                analysis_text.config(state="disabled")
            else:
                process_label.config(text="No se pudo detectar la postura.")
                analysis_text.config(state="normal")
                analysis_text.delete(1.0, tk.END)
                analysis_text.insert(tk.END, "No se pudo detectar la postura en la imagen.")
                analysis_text.config(state="disabled")

    def browse_file():
        """Abre el diálogo para seleccionar archivo de imagen"""
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
        if file_path:
            load_image(file_path)

    # Botón de browse
    browse_btn = Button(win, text="Browse files", bootstyle="primary", command=browse_file)
    browse_btn.place(x=650, y=170, width=150, height=50)

    # Box de upload
    upload_box = tk.Label(frame_upload,
        text="Arrastra y suelta tu imagen aquí\nFormatos permitidos: JPG, JPEG, PNG • Límite: 200MB",
        font=("Segoe UI", 12), bg="#16213e", fg="#ffffff", width=40, height=6, relief="groove", bd=2)
    upload_box.grid(row=0, column=0, padx=10, pady=10)
    upload_box.bind('<Button-1>', lambda e: browse_file())

def abrir_reba():
    """Abre la ventana del método REBA con análisis de imagen"""
    # Asegurar que la ventana principal mantenga su configuración
    root.configure(bg='#1a1a2e')
    
    win = tk.Toplevel(root)
    win.title('Método REBA')
    win.geometry('950x950')
    win.configure(bg='#1a1a2e')
    win.transient(root)  # Hacer la ventana dependiente pero no afectar la principal
    win.grab_set()  # Hacer la ventana modal

    # Canvas con scrollbar
    main_canvas = tk.Canvas(win, bg='#1a1a2e', highlightthickness=0)
    main_scrollbar = tk.Scrollbar(win, orient="vertical", command=main_canvas.yview)
    main_canvas.configure(yscrollcommand=main_scrollbar.set)
    main_scrollbar.pack(side="right", fill="y")
    main_canvas.pack(side="left", fill="both", expand=True)

    main_frame = tk.Frame(main_canvas, bg='#1a1a2e')
    main_canvas.create_window((0, 0), window=main_frame, anchor="nw")

    def update_scroll():
        win.update_idletasks()
        main_canvas.configure(scrollregion=main_canvas.bbox("all"))
    
    def on_mousewheel(event):
        try:
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        except:
            pass  # Ignorar errores si el canvas ya no existe
    
    main_frame.bind("<Configure>", lambda e: update_scroll())
    main_canvas.bind("<MouseWheel>", on_mousewheel)
    
    # Limpiar bindings cuando se cierre la ventana
    def on_closing():
        try:
            main_canvas.unbind("<MouseWheel>")
        except:
            pass
        win.grab_release()  # Liberar el grab
        win.destroy()
        # Asegurar que la ventana principal mantenga su configuración
        root.configure(bg='#1a1a2e')
        root.update()
    
    win.protocol("WM_DELETE_WINDOW", on_closing)

    # Título
    title = tk.Label(main_frame, text="🔬 Análisis Ergonómico con REBA", font=("Segoe UI", 28, "bold"), bg='#1a1a2e', fg='#ffffff')
    title.pack(pady=(30, 5))
    subtitle = tk.Label(main_frame, text="Envía una imagen de perfil completo (jpg o png)", font=("Segoe UI", 14), bg='#1a1a2e', fg='#bdc3c7')
    subtitle.pack(pady=(0, 20))

    # Frame de upload
    frame_upload = tk.Frame(main_frame, bg='#1a1a2e', bd=0)
    frame_upload.pack(pady=10)

    # Preview de imagen
    preview_frame = tk.Frame(main_frame, bg='#1a1a2e')
    preview_frame.pack(pady=20)
    preview_title = tk.Label(preview_frame, text="📷 Vista Previa de la Imagen", font=("Segoe UI", 16, "bold"), bg='#1a1a2e', fg='#ffffff')
    preview_title.pack()
    preview_img = tk.Label(preview_frame, bg='#1a1a2e')
    preview_img.pack(pady=10)

    # Label de proceso
    process_label = tk.Label(main_frame, text="", font=("Segoe UI", 13), bg='#1a1a2e', fg='#00d4aa', relief="groove", bd=2)
    process_label.pack(pady=10, fill="x", padx=80)

    # Frame de resultados
    results_frame = tk.Frame(main_frame, bg='#1a1a2e')
    results_frame.pack(pady=20, fill="x", expand=True)
    results_title = tk.Label(results_frame, text="📊 Resultados Detallados REBA", font=("Segoe UI", 16, "bold"), bg='#1a1a2e', fg='#ffffff')
    results_title.pack(pady=(0, 10))

    # Tabla de resultados
    columns = ("Segmento", "Ángulo (°)", "Puntuación", "Comentarios")
    results_table = ttk.Treeview(results_frame, columns=columns, show="headings", height=10)
    for col in columns:
        results_table.heading(col, text=col)
        results_table.column(col, width=180, anchor="center")
    results_table.pack(fill="x", padx=20)
    update_scroll()

    # Frame de análisis
    analysis_frame = tk.Frame(main_frame, bg='#1a1a2e')
    analysis_frame.pack(pady=20, fill="both", expand=True)
    analysis_title = tk.Label(analysis_frame, text="🧠 Análisis Descriptivo", font=("Segoe UI", 16, "bold"), bg='#1a1a2e', fg='#00d4aa')
    analysis_title.pack(anchor="center", padx=10)
    analysis_text = scrolledtext.ScrolledText(analysis_frame, font=("Consolas", 12), bg="#16213e", fg='#ffffff', height=12, wrap="word", relief="groove", bd=2)
    analysis_text.pack(fill="both", expand=True, padx=10, pady=10)
    analysis_text.insert(tk.END, "Aquí aparecerá el análisis descriptivo generado por IA...")
    analysis_text.config(state="disabled")

    def load_image(file_path):
        """Carga y procesa la imagen para análisis REBA"""
        img = Image.open(file_path)
        img.thumbnail((250, 250))
        img_tk = ImageTk.PhotoImage(img)
        preview_img.config(image=img_tk)
        preview_img.image = img_tk

        # Procesamiento con mediapipe
        image = cv2.imread(file_path)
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

                # Cálculo de ángulos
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

                # Limpiar y rellenar tabla
                for row in results_table.get_children():
                    results_table.delete(row)

                results_table.insert("", "end", values=("Tronco", ang_tronco, p_tronco, ""))
                results_table.insert("", "end", values=("Cuello", ang_cuello, p_cuello, ""))
                results_table.insert("", "end", values=("Piernas", ang_piernas, p_piernas, ""))
                results_table.insert("", "end", values=("Brazo", ang_brazo, p_brazo, ""))
                results_table.insert("", "end", values=("Antebrazo", ang_antebrazo, p_antebrazo, ""))
                results_table.insert("", "end", values=("Muñeca", ang_muneca, p_muneca, ""))
                results_table.insert("", "end", values=("➡ Grupo A (Tronco+Cuello+Piernas)", "-", score_A, ""))
                results_table.insert("", "end", values=("➡ Grupo B (Brazo+Antebrazo+Muñeca)", "-", score_B, ""))
                results_table.insert("", "end", values=("➡ Score C (Combinación)", "-", score_C, ""))
                results_table.insert("", "end", values=("✅ Puntuación Final", "-", score_final, nivel))
                update_scroll()

                process_label.config(text=f"Puntuación Final REBA: {score_final} | {nivel}")

                # Explicación con Gemini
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
                model = genai.GenerativeModel('gemini-2.5-flash-lite')
                response = model.generate_content(prompt)
                analysis_text.config(state="normal")
                analysis_text.delete(1.0, tk.END)
                analysis_text.insert(tk.END, response.text)
                analysis_text.config(state="disabled")
            else:
                process_label.config(text="No se pudo detectar la postura.")
                analysis_text.config(state="normal")
                analysis_text.delete(1.0, tk.END)
                analysis_text.insert(tk.END, "No se pudo detectar la postura en la imagen.")
                analysis_text.config(state="disabled")

    def browse_file():
        """Abre el diálogo para seleccionar archivo de imagen"""
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
        if file_path:
            load_image(file_path)

    # Botón de browse
    browse_btn = Button(win, text="Browse files", bootstyle="primary", command=browse_file)
    browse_btn.place(x=650, y=170, width=150, height=50)

    # Box de upload
    upload_box = tk.Label(frame_upload,
        text="Arrastra y suelta tu imagen aquí\nFormatos permitidos: JPG, JPEG, PNG • Límite: 200MB",
        font=("Segoe UI", 12), bg="#16213e", fg="#ffffff", width=40, height=6, relief="groove", bd=2)
    upload_box.grid(row=0, column=0, padx=10, pady=10)
    upload_box.bind('<Button-1>', lambda e: browse_file())

# Documentos
menu_title = tk.Label(menu_frame, text='Recursos del proyecto', font=('Segoe UI', 16, 'bold'), bg='#16213e', fg='#ffffff')
menu_title.pack(pady=(100,10))  # Aumentado el padding superior para evitar que el botón lo cubra
for doc in DOCUMENTOS:
    btn = tk.Button(menu_frame, text=doc, font=('Segoe UI', 13), bg='#00ced1', fg='#ffffff',
                    activebackground='#00d4aa', activeforeground='#16213e', relief='flat', bd=0,
                    command=lambda d=doc: abrir_documento(d))
    btn.pack(fill='x', padx=30, pady=8, ipady=8)

# Programas
prog_label = tk.Label(menu_frame, text='PROGRAMAS', font=('Segoe UI', 12, 'bold'), bg='#16213e', fg='#95a5a6')
prog_label.pack(pady=(30,5), anchor='w', padx=30)
btn_rula = tk.Button(menu_frame, text='Método RULA', font=('Segoe UI', 13), bg='#00d4aa', fg='#16213e',
                     activebackground='#00ced1', activeforeground='#ffffff', relief='flat', bd=0, command=abrir_rula)
btn_rula.pack(fill='x', padx=30, pady=8, ipady=8)
btn_reba = tk.Button(menu_frame, text='Método REBA', font=('Segoe UI', 13), bg='#00d4aa', fg='#16213e',
                     activebackground='#00ced1', activeforeground='#ffffff', relief='flat', bd=0, command=abrir_reba)
btn_reba.pack(fill='x', padx=30, pady=8, ipady=8)

# ========== CARRUSEL DE IMÁGENES ==========
carrusel_frame = tk.Frame(root, bg='#1a1a2e')
carrusel_frame.place(relx=0.35, rely=0.55, anchor='center', relwidth=0.5, relheight=0.8)
carrusel_frame.configure(relief='raised', bd=2)

# Contenedor de imagen principal
img_container = tk.Frame(carrusel_frame, bg='#1a1a2e', width=720, height=500)
img_container.pack(fill='both', expand=True, padx=20, pady=20)
img_container.pack_propagate(False)

img_label = tk.Label(img_container, bg='#1a1a2e')
img_label.pack(expand=True, fill='both')

# Información del carrusel (más limpia)
info_container = tk.Frame(carrusel_frame, bg='#1a1a2e')
info_container.pack(fill='x', padx=20, pady=(0,20))

img_subdesc = tk.Label(
    info_container,
    text='Universidad Nacional Mayor de San Marcos',
    font=('Segoe UI', 12, 'bold'),
    bg='#1a1a2e',
    fg='#f8f9fa'
)
img_subdesc.pack()

indicadores = []
ind_frame = tk.Frame(carrusel_frame, bg='#1a1a2e')
ind_frame.pack(pady=(0,10))
for i in range(len(IMAGENES_CARRUSEL)):
    dot = tk.Label(ind_frame, text='●', font=('Segoe UI', 16), fg='#bdc3c7', bg='#1a1a2e')
    dot.pack(side='left', padx=8)
    indicadores.append(dot)

carrusel_index = 0

def mostrar_imagen(idx):
    """Muestra la imagen del carrusel en el índice dado"""
    try:
        img = Image.open(IMAGENES_CARRUSEL[idx])
        img_container.update_idletasks()
        container_width = img_container.winfo_width()
        container_height = img_container.winfo_height()

        if container_width > 1 and container_height > 1:
            scale = max(container_width / img.width, container_height / img.height)
            new_width = int(img.width * scale)
            new_height = int(img.height * scale)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            left = max((new_width - container_width) // 2, 0)
            top = max((new_height - container_height) // 2, 0)
            right = left + container_width
            bottom = top + container_height
            img = img.crop((left, top, right, bottom))
        else:
            img = img.resize((700, 520), Image.Resampling.LANCZOS)

        img_tk = ImageTk.PhotoImage(img)

        img_label.config(image=img_tk, text='')
        img_label.image = img_tk
        for j, dot in enumerate(indicadores):
            dot.config(fg='#00d4aa' if j==idx else '#bdc3c7')
    except Exception as e:
        img_label.config(image='', text='[Imagen no disponible]', fg='#95a5a6', font=('Segoe UI', 14))
        img_label.image = None

def carrusel_loop():
    """Loop automático del carrusel de imágenes"""
    global carrusel_index
    carrusel_index = (carrusel_index + 1) % len(IMAGENES_CARRUSEL)
    mostrar_imagen(carrusel_index)
    root.after(5000, carrusel_loop)

# Variable para almacenar el último tamaño de la ventana
last_window_size = None

# Función para ajustar componentes al redimensionar
def on_window_resize(event=None):
    """Ajusta los componentes cuando se redimensiona la ventana"""
    global last_window_size
    # Solo procesar si el evento es de la ventana principal
    if event and event.widget == root:
        # Obtener el nuevo tamaño de la ventana
        current_size = (root.winfo_width(), root.winfo_height())
        # Solo actualizar si el tamaño realmente cambió
        if last_window_size != current_size:
            last_window_size = current_size
            # Esperar a que el contenedor se actualice antes de redimensionar la imagen
            root.after(10, lambda: mostrar_imagen(carrusel_index))

# Vincular el evento de redimensionamiento solo a la ventana principal
root.bind('<Configure>', on_window_resize)

# Inicializar carrusel
mostrar_imagen(carrusel_index)
root.after(5000, carrusel_loop)

# ========== PANEL DE INFORMACIÓN (DERECHA) ==========
info_frame = tk.Frame(root, bg='#0f1419')
info_frame.place(relx=0.73, rely=0.053, relwidth=0.27, relheight=0.93)
info_frame.configure(relief='raised', bd=1)

# Título del panel
panel_title = tk.Label(info_frame, text='INFORMACIÓN DEL PROYECTO', font=('Segoe UI', 12, 'bold'), bg='#0f1419', fg='#95a5a6')
panel_title.pack(pady=(20,30), padx=25, anchor='w')

# Información de la facultad y logo
faculty_frame = tk.Frame(info_frame, bg='#0f1419')
faculty_frame.pack(fill='x', padx=25, pady=(0,25))

faculty_label = tk.Label(
    faculty_frame,
    text='FACULTAD DE\nINGENIERÍA\nINDUSTRIAL',
    font=('Segoe UI', 16, 'bold'),
    bg='#0f1419',
    fg='#ffffff',
    justify='left'
)
faculty_label.pack(side='left')

logo_path = os.path.join(SCRIPT_DIR, 'static', 'images', 'logo.png')
try:
    logo_image = Image.open(logo_path)
    logo_image = logo_image.convert("RGBA")
    logo_image.thumbnail((140, 120), Image.Resampling.LANCZOS)
    logo_photo = ImageTk.PhotoImage(logo_image)
    logo_label = tk.Label(faculty_frame, image=logo_photo, bg='#0f1419')
    logo_label.image = logo_photo
    logo_label.pack(side='right', padx=(20, 0))
except Exception:
    logo_label = tk.Label(
        faculty_frame,
        text='LOGO DE LA\nFACULTAD',
        font=('Segoe UI', 12, 'bold'),
        bg='#0f1419',
        fg='#ffffff',
        relief='groove',
        bd=2,
        padx=20,
        pady=20,
        justify='center'
    )
    logo_label.pack(side='right', padx=(20, 0))

# Título del proyecto
info_proj = tk.Label(info_frame, text='TÍTULO DEL PROYECTO', font=('Segoe UI', 10, 'bold'), bg='#0f1419', fg='#95a5a6')
info_proj.pack(anchor='w', padx=25, pady=(0,8))
info_proj_title = tk.Label(info_frame, text='PLAN DE CONTINGENCIA', font=('Segoe UI', 13, 'bold'), bg='#0f1419', fg='#00d4aa', justify='left')
info_proj_title.pack(anchor='w', padx=25, pady=(0,25))

# Curso
info_curso = tk.Label(info_frame, text='CURSO', font=('Segoe UI', 10, 'bold'), bg='#0f1419', fg='#95a5a6')
info_curso.pack(anchor='w', padx=25, pady=(0,8))
info_curso_name = tk.Label(info_frame, text='Prevención y Control de\nRiesgos Laborales y\nAmbientales', font=('Segoe UI', 13, 'bold'), bg='#0f1419', fg='#ffffff', justify='left')
info_curso_name.pack(anchor='w', padx=25, pady=(0,25))

# Integrantes
info_integrantes = tk.Label(info_frame, text='INTEGRANTES', font=('Segoe UI', 10, 'bold'), bg='#0f1419', fg='#95a5a6')
info_integrantes.pack(anchor='w', padx=25, pady=(0,8))
grupo_label = tk.Label(info_frame, text='Grupo 04', font=('Segoe UI', 12, 'bold'), bg='#0f1419', fg='#ffffff')
grupo_label.pack(anchor='w', padx=25, pady=(0,8))
integrantes_lista = [
    'Bravo Ontón, Estefany - 22170102',
    'Cabello Wong, Aarón - 21170027', 
    'Chambi Mamani, Anelhi - 22170104',
    'Quispe Manosalva, Karen - 22170116',
    'Rojas Gonzales, Mariana - 22170305',
    'Tito Flores, María - 22170288'
]
for integrante in integrantes_lista:
    tk.Label(info_frame, text=f'• {integrante}', font=('Segoe UI', 11), bg='#0f1419', fg='#00d4aa').pack(anchor='w', padx=40, pady=1)

# ========== INSTRUCCIONES DE ACTUALIZACIÓN ==========
# Texto eliminado por solicitud del usuario

# ========== INICIAR APLICACIÓN ==========
if __name__ == "__main__":
    root.mainloop()