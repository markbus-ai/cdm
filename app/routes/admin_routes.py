"""
Rutas del panel de administración
"""
from flask import Blueprint
from app.controllers.admin_controller import AdminController

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Dashboard - Ruta raíz /admin
@admin_bp.route('/')
@admin_bp.route('/dashboard')
def dashboard():
    """Panel de administración - Dashboard principal"""
    return AdminController.dashboard()

# API Endpoints
@admin_bp.route('/api/stats')
def get_stats():
    """Obtener estadísticas generales"""
    return AdminController.get_stats()

@admin_bp.route('/api/contacts')
def get_contacts():
    """Obtener contactos"""
    return AdminController.get_contacts()

@admin_bp.route('/api/conversations')
def get_conversations():
    """Obtener conversaciones del chatbot"""
    return AdminController.get_conversations()

@admin_bp.route('/api/page-views')
def get_page_views():
    """Obtener vistas de página"""
    return AdminController.get_page_views()

@admin_bp.route('/api/analytics-chart')
def get_analytics_chart():
    """Obtener datos para gráficos"""
    return AdminController.get_analytics_chart()
