"""
Punto de entrada de la aplicación Flask
Código Del Mar - Sitio web corporativo con SSR y chatbot AI
"""
import os
from app import create_app

# Crear aplicación
env = os.getenv('FLASK_ENV', 'development')
app = create_app(env)

if __name__ == '__main__':
    app.run(
        debug=app.config['DEBUG'],
        host='0.0.0.0',
        port=5000
    )
