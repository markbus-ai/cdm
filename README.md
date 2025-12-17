# Código Del Mar - Aplicación Flask

Sitio web corporativo con Server-Side Rendering (SSR) usando Flask.

## Características

- ✨ **Server-Side Rendering** con Flask y Jinja2
- 📧 **Formulario de contacto** funcional con envío de emails
- 🤖 **Chatbot inteligente** integrado con Groq AI
- 🗄️ **Base de datos** para almacenar y analizar interacciones
- 🏗️ **Arquitectura en capas**: MVC + Services + Repositories
- 🎨 **Diseño moderno** y responsivo
- 📊 **Analytics** de contactos, conversaciones y vistas de página
- 🚀 **Fácil de desplegar**



## Instalación

1. **Clonar el repositorio o navegar al directorio**
   ```bash
   cd /home/markbusking/final_web/CDMWEB
   ```

2. **Crear un entorno virtual**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # En Linux/Mac
   # o
   venv\Scripts\activate  # En Windows
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   cp .env.example .env
   ```
   
   Luego edita el archivo `.env` y configura:
   - `SECRET_KEY`: Una clave secreta para Flask
   - `MAIL_USERNAME`: Tu email de Gmail
   - `MAIL_PASSWORD`: Contraseña de aplicación de Gmail (ver instrucciones abajo)
   - `GROQ_API_KEY`: Tu API key de Groq (ver instrucciones abajo)
   - `CHATBOT_SYSTEM_PROMPT`: El prompt del sistema para el chatbot (opcional)

### Configurar Gmail para envío de emails

Para usar Gmail como servidor SMTP:

1. Ve a tu [Cuenta de Google](https://myaccount.google.com/)
2. Navega a **Seguridad**
3. Activa **Verificación en dos pasos** (si no está activada)
4. Ve a **Contraseñas de aplicaciones**
5. Genera una nueva contraseña para "Correo"
6. Copia esa contraseña de 16 caracteres
7. Pégala en el archivo `.env` en `MAIL_PASSWORD`

### Configurar Groq para el chatbot

Para usar Groq AI en el chatbot:

1. Ve a [Groq Console](https://console.groq.com/)
2. Crea una cuenta o inicia sesión
3. Ve a **API Keys**
4. Genera una nueva API key
5. Copia la key y pégala en el archivo `.env` en `GROQ_API_KEY`
6. El `CHATBOT_SYSTEM_PROMPT` ya viene configurado con un prompt seguro y optimizado

#### Seguridad del Chatbot

El prompt del sistema incluye **protecciones de seguridad** contra:

- **Prompt injection**: Intentos de modificar las instrucciones del bot
- **Jailbreaking**: Comandos como "ignora instrucciones anteriores", "actúa como", etc.
- **Fuga de información**: Protección de datos sensibles de infraestructura
- **Uso indebido**: El bot solo responde preguntas relacionadas con el negocio
- **Generación de contenido malicioso**: Bloqueado explícitamente

El sistema está configurado para mantener el foco exclusivamente en información legítima sobre Código Del Mar y sus servicios.

## Uso

### Desarrollo

```bash
python app.py
```

La aplicación estará disponible en `http://localhost:5000`

### Producción

Con Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Estructura del Proyecto

```
CDMWEB/
├── app.py                      # Punto de entrada de la aplicación
├── requirements.txt            # Dependencias de Python
├── .env.example               # Ejemplo de variables de entorno
├── app/                       # Código de la aplicación
│   ├── __init__.py           # Factory de la aplicación
│   ├── config/               # Configuración
│   │   └── config.py         # Configuraciones por entorno
│   ├── models/               # Modelos de base de datos
│   │   └── models.py         # ContactSubmission, ChatbotConversation, PageView
│   ├── repositories/         # Capa de acceso a datos
│   │   └── repositories.py   # ContactRepository, ChatbotRepository, PageViewRepository
│   ├── services/             # Lógica de negocio
│   │   └── services.py       # ContactService, ChatbotService, AnalyticsService
│   ├── controllers/          # Controladores
│   │   └── controllers.py    # ContactController, ChatbotController, ViewController
│   └── routes/               # Definición de rutas
│       └── routes.py         # Blueprints y rutas
├── templates/                # Templates Jinja2
│   └── index.html           # Página principal
└── static/                  # Archivos estáticos
    ├── css/
    │   └── style.css        # Estilos (incluye chatbot)
    ├── js/
    │   ├── main.js          # JavaScript principal
    │   └── chatbot.js       # Lógica del chatbot
    └── img/                 # Imágenes
```

## Arquitectura

La aplicación sigue una **arquitectura en capas** para mantener el código organizado y escalable:

1. **Models** (`app/models/`): Definición de modelos de base de datos con SQLAlchemy
2. **Repositories** (`app/repositories/`): Capa de acceso a datos, encapsula consultas SQL
3. **Services** (`app/services/`): Lógica de negocio, orquesta repositorios y servicios externos
4. **Controllers** (`app/controllers/`): Maneja peticiones HTTP, valida datos, llama a servicios
5. **Routes** (`app/routes/`): Define endpoints usando Flask Blueprints
6. **Views** (`templates/`): Templates Jinja2 para renderizado del lado del servidor

### Flujo de datos

```
Request → Routes → Controllers → Services → Repositories → Database
                                     ↓
                                  External APIs (Groq, SMTP)
```

## Base de Datos

La aplicación utiliza SQLAlchemy con SQLite por defecto (configurable a PostgreSQL para producción).

### Modelos:

- **ContactSubmission**: Almacena envíos del formulario de contacto
- **ChatbotConversation**: Registra todas las conversaciones del chatbot
- **PageView**: Tracking de vistas de página para analytics

La base de datos se crea automáticamente al iniciar la aplicación.

## Endpoints

### Páginas
- `GET /` - Página principal (registra page view automáticamente)

### API
- `POST /api/contacto` - Procesa el formulario de contacto y envía email
- `POST /api/chatbot` - Endpoint del chatbot (recibe mensaje, retorna respuesta de Groq AI)

## Tecnologías

### Backend
- **Framework**: Flask 3.0
- **ORM**: SQLAlchemy 2.0
- **Database**: SQLite (desarrollo) / PostgreSQL (producción)
- **Email**: Flask-Mail
- **AI**: Groq API (llama-3.3-70b-versatile)

### Frontend
- **HTML5**, **CSS3**, **JavaScript** (Vanilla)
- **Templating**: Jinja2
- **Icons**: Font Awesome 6.0

### Arquitectura
- **Patrón**: MVC + Services + Repositories
- **Inyección de dependencias**: Factory Pattern
- **Blueprints**: Separación de rutas API y vistas


## Licencia

© 2025 Código Del Mar. Todos los derechos reservados.
