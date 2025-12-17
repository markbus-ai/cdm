"""
Rutas de la aplicación
"""
from flask import Blueprint, render_template
from app.controllers.controllers import ContactController, ChatbotController, ViewController

# Crear blueprints
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Controladores (se inicializarán en __init__.py)
contact_controller = None
chatbot_controller = None

def init_routes(app, mail):
    """Inicializar rutas con dependencias"""
    global contact_controller, chatbot_controller
    
    from app.services.services import ContactService, ChatbotService
    
    # Inicializar servicios
    contact_service = ContactService(mail, app.config)
    chatbot_service = ChatbotService(app.config)
    
    # Inicializar controladores
    contact_controller = ContactController(contact_service)
    chatbot_controller = ChatbotController(chatbot_service)

# ============================================
# RUTAS PRINCIPALES
# ============================================

@main_bp.route('/')
def index():
    """Página principal"""
    ViewController.track_page_view()
    return render_template('index.html')

# ============================================
# RUTAS API
# ============================================

@api_bp.route('/contacto', methods=['POST'])
def contacto():
    """Endpoint del formulario de contacto"""
    return contact_controller.submit_contact()

@api_bp.route('/chatbot', methods=['POST'])
def chatbot():
    """Endpoint del chatbot"""
    return chatbot_controller.process_message()
