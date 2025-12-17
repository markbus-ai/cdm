"""
Rutas de autenticación
"""
from flask import Blueprint
from app.controllers.auth_controller import AuthController

auth_bp = Blueprint('auth', __name__, url_prefix='/admin/auth')

@auth_bp.route('/login', methods=['GET'])
def login_page():
    """Página de login"""
    return AuthController.login_page()

@auth_bp.route('/login', methods=['POST'])
def login():
    """Procesar login"""
    return AuthController.login()

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Cerrar sesión"""
    return AuthController.logout()

@auth_bp.route('/verify', methods=['GET'])
def verify():
    """Verificar sesión actual"""
    return AuthController.verify()
