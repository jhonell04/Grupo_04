# 📊 Plataforma de Evaluación Ergonómica - UNMSM

Una aplicación web moderna para la evaluación ergonómica de puestos de trabajo utilizando los métodos RULA y REBA, desarrollada con Flask y tecnologías de vanguardia.

## 🚀 Características

### ✨ Interfaz Moderna
- **Diseño responsive** que se adapta a cualquier dispositivo
- **Tema oscuro** elegante y profesional
- **Sidebar deslizable** con navegación intuitiva
- **Carrusel de imágenes** automático
- **Animaciones suaves** y efectos visuales

### 🔬 Análisis Ergonómico
- **Método RULA** (Rapid Upper Limb Assessment)
- **Método REBA** (Rapid Entire Body Assessment)
- **Detección automática de posturas** con MediaPipe
- **Análisis con IA** usando Google Gemini
- **Cálculo de ángulos** corporales en tiempo real
- **Recomendaciones personalizadas**

### 📋 Plan de Contingencia
- **Documentación completa** del plan contra incendios
- **Navegación interactiva** por secciones
- **Elementos desplegables** para mejor organización
- **Enlaces a documentos** externos

## 🛠️ Tecnologías Utilizadas

### Backend
- **Flask** - Framework web ligero
- **OpenCV** - Procesamiento de imágenes
- **MediaPipe** - Detección de posturas corporales
- **Google Gemini AI** - Análisis inteligente
- **NumPy** - Cálculos matemáticos

### Frontend
- **HTML5** - Estructura semántica
- **CSS3** - Estilos modernos con variables y gradientes
- **JavaScript ES6+** - Interactividad avanzada
- **Font Awesome** - Iconografía profesional

### Herramientas
- **Pillow** - Manipulación de imágenes
- **Werkzeug** - Utilidades de seguridad

## 📦 Instalación

### Prerrequisitos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Pasos de Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd plataforma-ergonomia
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   # En Windows:
   venv\Scripts\activate
   # En Linux/Mac:
   source venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   # Crear archivo .env
   echo "GEMINI_API_KEY=tu_clave_api_aqui" > .env
   ```

5. **Ejecutar la aplicación**
   ```bash
   python app.py
   ```

6. **Abrir en el navegador**
   ```
   http://localhost:5000
   ```

## 🎯 Uso

### Análisis RULA
1. Navega a la sección "Método RULA"
2. Sube una imagen de perfil de la persona trabajando
3. La aplicación detectará automáticamente la postura
4. Obtén el análisis completo con recomendaciones

### Análisis REBA
1. Navega a la sección "Método REBA"
2. Sube una imagen de perfil completo
3. Recibe el análisis de todo el cuerpo
4. Consulta las recomendaciones específicas

### Plan de Contingencia
1. Accede a la sección "Plan de Contingencia"
2. Navega por las diferentes secciones
3. Explora el contenido desplegable
4. Descarga documentos relacionados

## 📁 Estructura del Proyecto

```
plataforma-ergonomia/
├── app.py                 # Aplicación principal Flask
├── requirements.txt       # Dependencias de Python
├── README.md             # Documentación del proyecto
├── static/               # Archivos estáticos
│   ├── css/             # Hojas de estilo
│   │   ├── main.css     # Estilos principales
│   │   ├── rula.css     # Estilos específicos RULA
│   │   ├── reba.css     # Estilos específicos REBA
│   │   └── plan.css     # Estilos específicos Plan
│   ├── js/              # Scripts JavaScript
│   │   ├── main.js      # Funcionalidades principales
│   │   ├── rula.js      # Lógica RULA
│   │   ├── reba.js      # Lógica REBA
│   │   └── plan.js      # Lógica Plan de Contingencia
│   ├── images/          # Imágenes del proyecto
│   └── uploads/         # Imágenes subidas por usuarios
├── templates/            # Plantillas HTML
│   ├── index.html       # Página principal
│   ├── rula.html        # Página RULA
│   ├── reba.html        # Página REBA
│   └── plan_contingencia.html # Página Plan
└── archivos/            # Documentos del proyecto
    └── documentos/      # PDFs y archivos de referencia
```

## 🔧 Configuración

### Variables de Entorno
```bash
# .env
GEMINI_API_KEY=tu_clave_api_de_google_gemini
FLASK_ENV=development
FLASK_DEBUG=True
```

### Configuración de Flask
```python
# app.py
app.config['SECRET_KEY'] = 'tu_clave_secreta'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
```

## 🚀 Despliegue

### Desarrollo Local
```bash
python app.py
```

### Producción
```bash
# Usando Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Usando Waitress (Windows)
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

## 📊 Métodos Ergonómicos

### RULA (Rapid Upper Limb Assessment)
- **Propósito**: Evaluar posturas del miembro superior
- **Aplicación**: Trabajos de oficina, manufactura ligera
- **Escala**: 1-7 (1=aceptable, 7=riesgo muy alto)

### REBA (Rapid Entire Body Assessment)
- **Propósito**: Evaluar posturas de todo el cuerpo
- **Aplicación**: Trabajos industriales, construcción
- **Escala**: 0-15+ (0-1=bajo, 10+=muy alto)

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👥 Equipo

- **Universidad**: Universidad Nacional Mayor de San Marcos
- **Escuela**: Ingeniería de Seguridad y Salud en el Trabajo
- **Grupo**: Grupo 4
- **Curso**: Ergonomía y Seguridad Industrial

## 📞 Contacto

Para preguntas o sugerencias, contacta al equipo del proyecto.

## 🙏 Agradecimientos

- Google MediaPipe por la detección de posturas
- Google Gemini por el análisis con IA
- Flask por el framework web
- La comunidad de desarrolladores de código abierto

---

**Desarrollado con ❤️ para la comunidad ergonómica**
