"""
Controlador para autenticación JWT
"""
from flask import render_template, request, jsonify, make_response, current_app, redirect, url_for
from app.services.services import AuthService
from functools import wraps

def require_jwt_auth(f):
    """Decorator para proteger rutas admin con JWT"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Obtener token de cookie
        token = request.cookies.get(current_app.config['JWT_COOKIE_NAME'])

        if not token:
            # Si es una petición HTML, redirigir al login
            if request.path and not request.path.startswith('/admin/api/'):
                return redirect(url_for('auth.login_page'))
            # Si es API, devolver JSON
            return jsonify({
                'success': False,
                'message': 'No autenticado'
            }), 401

        # Verificar token
        payload, error = AuthService.verify_jwt(token)
        if error:
            # Si es una petición HTML, redirigir al login
            if request.path and not request.path.startswith('/admin/api/'):
                return redirect(url_for('auth.login_page'))
            # Si es API, devolver JSON
            return jsonify({
                'success': False,
                'message': error
            }), 401

        # Agregar info de usuario al request
        request.admin_user = payload

        return f(*args, **kwargs)
    return decorated_function

class AuthController:
    """Controlador para autenticación de administradores"""

    @staticmethod
    def login_page():
        """Renderizar página de login"""
        # Si ya está autenticado, redirigir a dashboard
        token = request.cookies.get(current_app.config['JWT_COOKIE_NAME'])
        if token:
            payload, error = AuthService.verify_jwt(token)
            if not error:
                return redirect(url_for('admin.dashboard'))

        return render_template('admin/login.html')

    @staticmethod
    def login():
        """Procesar login y generar JWT"""
        try:
            data = request.get_json()
            username = data.get('username')
            password = data.get('password')

            if not username or not password:
                return jsonify({
                    'success': False,
                    'message': 'Usuario y contraseña requeridos'
                }), 400

            # Autenticar
            token, error = AuthService.authenticate(username, password)

            if error:
                return jsonify({
                    'success': False,
                    'message': error
                }), 401

            # Crear respuesta con cookie
            response = make_response(jsonify({
                'success': True,
                'message': 'Login exitoso'
            }), 200)

            # Configurar cookie httpOnly
            response.set_cookie(
                current_app.config['JWT_COOKIE_NAME'],
                token,
                httponly=current_app.config['JWT_COOKIE_HTTPONLY'],
                secure=current_app.config['JWT_COOKIE_SECURE'],
                samesite=current_app.config['JWT_COOKIE_SAMESITE'],
                max_age=current_app.config['JWT_EXPIRATION_HOURS'] * 3600
            )

            return response

        except Exception as e:
            current_app.logger.error(f'Error en login: {str(e)}')
            return jsonify({
                'success': False,
                'message': 'Error en el servidor'
            }), 500

    @staticmethod
    def logout():
        """Cerrar sesión eliminando JWT cookie"""
        response = make_response(jsonify({
            'success': True,
            'message': 'Sesión cerrada'
        }), 200)

        # Eliminar cookie
        response.set_cookie(
            current_app.config['JWT_COOKIE_NAME'],
            '',
            httponly=True,
            secure=current_app.config['JWT_COOKIE_SECURE'],
            samesite=current_app.config['JWT_COOKIE_SAMESITE'],
            max_age=0
        )

        return response

    @staticmethod
    @require_jwt_auth
    def verify():
        """Verificar validez del JWT actual"""
        return jsonify({
            'success': True,
            'user': {
                'username': request.admin_user['username'],
                'admin_id': request.admin_user['admin_id']
            }
        }), 200
