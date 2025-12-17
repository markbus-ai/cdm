"""
Controladores para manejar las peticiones
"""
from flask import request, jsonify, current_app
from app.services.services import ContactService, ChatbotService, AnalyticsService

class ContactController:
    """Controlador para el formulario de contacto"""
    
    def __init__(self, contact_service):
        self.contact_service = contact_service
    
    def submit_contact(self):
        """Procesar envío del formulario de contacto"""
        try:
            # Obtener datos del formulario
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            message = request.form.get('message', '').strip()
            
            # Validar
            if not all([name, email, message]):
                return jsonify({
                    'success': False,
                    'message': 'Todos los campos son requeridos'
                }), 400
            
            # Obtener metadata
            ip_address = request.remote_addr
            user_agent = request.headers.get('User-Agent', '')
            
            # Procesar contacto
            email_sent, contact = self.contact_service.process_contact(
                name=name,
                email=email,
                message=message,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            if email_sent:
                return jsonify({
                    'success': True,
                    'message': '¡Mensaje enviado con éxito! Nos pondremos en contacto contigo pronto.'
                }), 200
            else:
                return jsonify({
                    'success': True,
                    'message': 'Tu mensaje ha sido recibido. Te contactaremos pronto.'
                }), 200
                
        except Exception as e:
            current_app.logger.error(f'Error en submit_contact: {str(e)}')
            return jsonify({
                'success': False,
                'message': 'Hubo un error al enviar el mensaje. Por favor, intenta nuevamente.'
            }), 500

class ChatbotController:
    """Controlador para el chatbot"""
    
    def __init__(self, chatbot_service):
        self.chatbot_service = chatbot_service
    
    def process_message(self):
        """Procesar mensaje del chatbot"""
        try:
            # Obtener datos
            data = request.get_json()
            user_message = data.get('message', '').strip()
            conversation_history = data.get('history', [])
            session_id = data.get('session_id', request.remote_addr)  # Usar IP como session_id por defecto
            
            if not user_message:
                return jsonify({
                    'success': False,
                    'message': 'El mensaje no puede estar vacío'
                }), 400
            
            # Obtener metadata
            ip_address = request.remote_addr
            user_agent = request.headers.get('User-Agent', '')
            
            # Procesar mensaje
            bot_response, response_time_ms = self.chatbot_service.process_message(
                session_id=session_id,
                user_message=user_message,
                conversation_history=conversation_history,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            return jsonify({
                'success': True,
                'message': bot_response,
                'model': current_app.config['GROQ_MODEL'],
                'response_time_ms': response_time_ms
            }), 200
            
        except Exception as e:
            current_app.logger.error(f'Error en chatbot: {str(e)}')
            
            # Mensaje de error específico si no está configurado
            if 'no configurado' in str(e).lower():
                return jsonify({
                    'success': False,
                    'message': 'El chatbot no está configurado. Por favor, configura GROQ_API_KEY.'
                }), 503
            
            return jsonify({
                'success': False,
                'message': 'Hubo un error al procesar tu mensaje. Por favor, intenta nuevamente.'
            }), 500

class ViewController:
    """Controlador para las vistas"""
    
    @staticmethod
    def track_page_view():
        """Registrar vista de página"""
        try:
            path = request.path
            ip_address = request.remote_addr
            user_agent = request.headers.get('User-Agent', '')
            referrer = request.referrer
            
            AnalyticsService.track_page_view(
                path=path,
                ip_address=ip_address,
                user_agent=user_agent,
                referrer=referrer
            )
        except Exception as e:
            # No fallar si hay error en analytics
            current_app.logger.error(f'Error tracking page view: {str(e)}')
