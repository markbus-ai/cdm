"""
Inicialización de la aplicación Flask
"""
from flask import Flask
from flask_mail import Mail
from app.models.models import db
from app.config.config import config

mail = Mail()

def create_app(config_name='default'):
    """Factory para crear la aplicación Flask"""
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='../static')
    
    # Cargar configuración
    app.config.from_object(config[config_name])
    
    # Inicializar extensiones
    db.init_app(app)
    mail.init_app(app)
    
    # Registrar blueprints
    from app.routes.routes import main_bp, api_bp, init_routes
    from app.routes.admin_routes import admin_bp
    from app.routes.auth_routes import auth_bp

    # Inicializar rutas con dependencias
    with app.app_context():
        init_routes(app, mail)

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)

    # Crear tablas (con manejo de errores para workers concurrentes)
    with app.app_context():
        try:
            db.create_all()
            # Seed admin user if no admins exist
            _seed_admin_user(app)
        except Exception as e:
            # Ignorar errores si las tablas ya existen (multiple workers)
            app.logger.debug(f"Database initialization warning: {e}")

    return app

def _seed_admin_user(app):
    """Crear usuario admin por defecto si no existe ninguno"""
    from app.repositories.repositories import AdminRepository

    try:
        if AdminRepository.count_total() == 0:
            default_username = app.config.get('ADMIN_DEFAULT_USERNAME', 'admin')
            default_password = app.config.get('ADMIN_DEFAULT_PASSWORD', 'admin')

            AdminRepository.create(default_username, default_password)
            app.logger.info(f"Admin user '{default_username}' created with default password")
    except Exception as e:
        app.logger.debug(f"Admin user seeding warning: {e}")
