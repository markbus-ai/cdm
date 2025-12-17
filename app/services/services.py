"""
Servicios de lógica de negocio
"""
from flask_mail import Message
from groq import Groq
import time
import jwt
from datetime import datetime, timedelta
from flask import current_app
from app.repositories.repositories import ContactRepository, ChatbotRepository, PageViewRepository, AdminRepository

class ContactService:
    """Servicio para gestionar contactos"""
    
    def __init__(self, mail, config):
        self.mail = mail
        self.config = config
    
    def process_contact(self, name, email, message, ip_address=None, user_agent=None):
        """Procesar un contacto: guardar en DB y enviar email"""
        # Guardar en base de datos
        contact = ContactRepository.create(
            name=name,
            email=email,
            message=message,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Enviar email
        try:
            self._send_email(name, email, message)
            ContactRepository.mark_email_sent(contact.id)
            return True, contact
        except Exception as e:
            # Aunque falle el email, el contacto ya está guardado
            return False, contact
    
    def _send_email(self, name, email, message):
        """Enviar email de notificación"""
        msg = Message(
            subject=f'Nuevo mensaje de contacto de {name}',
            recipients=[self.config['MAIL_DEFAULT_SENDER']],
            reply_to=email
        )
        
        msg.body = f"""
Nuevo mensaje de contacto recibido:

Nombre: {name}
Email: {email}

Mensaje:
{message}

---
Este mensaje fue enviado desde el formulario de contacto de Código Del Mar.
        """
        
        msg.html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px;">
                    <h2 style="color: #0077be; border-bottom: 2px solid #0077be; padding-bottom: 10px;">
                        Nuevo Mensaje de Contacto
                    </h2>
                    <div style="margin: 20px 0;">
                        <p><strong>Nombre:</strong> {name}</p>
                        <p><strong>Email:</strong> <a href="mailto:{email}">{email}</a></p>
                    </div>
                    <div style="background-color: #f9f9f9; padding: 15px; border-left: 4px solid #0077be; margin: 20px 0;">
                        <p><strong>Mensaje:</strong></p>
                        <p style="white-space: pre-wrap;">{message}</p>
                    </div>
                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    <p style="font-size: 12px; color: #666;">
                        Este mensaje fue enviado desde el formulario de contacto de Código Del Mar.
                    </p>
                </div>
            </body>
        </html>
        """
        
        self.mail.send(msg)

class ChatbotService:
    """Servicio para gestionar el chatbot"""
    
    def __init__(self, config):
        self.config = config
        self.groq_client = None
        if config.get('GROQ_API_KEY'):
            self.groq_client = Groq(api_key=config['GROQ_API_KEY'])
    
    def process_message(self, session_id, user_message, conversation_history, 
                       ip_address=None, user_agent=None):
        """Procesar un mensaje del chatbot"""
        if not self.groq_client:
            raise Exception('Chatbot no configurado. Falta GROQ_API_KEY')
        
        # Construir mensajes
        messages = []
        
        # System prompt
        if self.config.get('CHATBOT_SYSTEM_PROMPT'):
            messages.append({
                'role': 'system',
                'content': self.config['CHATBOT_SYSTEM_PROMPT']
            })
        
        # Historial
        messages.extend(conversation_history)
        
        # Mensaje actual
        messages.append({
            'role': 'user',
            'content': user_message
        })
        
        # Llamar a Groq y medir tiempo
        start_time = time.time()
        
        chat_completion = self.groq_client.chat.completions.create(
            messages=messages,
            model=self.config.get('GROQ_MODEL', 'llama-3.3-70b-versatile'),
            temperature=0.7,
            max_tokens=1024,
            top_p=1,
            stream=False
        )
        
        end_time = time.time()
        response_time_ms = int((end_time - start_time) * 1000)
        
        # Extraer respuesta
        bot_response = chat_completion.choices[0].message.content
        
        # Guardar en base de datos
        ChatbotRepository.create(
            session_id=session_id,
            user_message=user_message,
            bot_response=bot_response,
            model_used=self.config.get('GROQ_MODEL'),
            ip_address=ip_address,
            user_agent=user_agent,
            response_time_ms=response_time_ms
        )
        
        return bot_response, response_time_ms

class AnalyticsService:
    """Servicio para análisis y métricas"""
    
    @staticmethod
    def track_page_view(path, ip_address=None, user_agent=None, referrer=None):
        """Registrar una vista de página"""
        return PageViewRepository.create(
            path=path,
            ip_address=ip_address,
            user_agent=user_agent,
            referrer=referrer
        )
    
    @staticmethod
    def get_dashboard_stats():
        """Obtener estadísticas completas para dashboard"""
        try:
            # Métricas generales
            total_contacts = ContactRepository.count_total() or 0
            total_conversations = ChatbotRepository.count_total() or 0
            total_page_views = PageViewRepository.count_total() or 0
            unique_visitors = PageViewRepository.count_unique_visitors(7) or 0
            unique_sessions = ChatbotRepository.count_unique_sessions() or 0

            # Calcular tasas
            chatbot_engagement_rate = round((unique_sessions / unique_visitors * 100) if unique_visitors > 0 else 0, 1)
            contact_conversion_rate = round((total_contacts / unique_visitors * 100) if unique_visitors > 0 else 0, 1)

            return {
                # Métricas generales
                'total_contacts': total_contacts,
                'total_conversations': total_conversations,
                'total_page_views': total_page_views,
                'unique_visitors_7d': unique_visitors,
                'unique_chat_sessions': unique_sessions,

                # Tasas y conversiones
                'chatbot_engagement_rate': chatbot_engagement_rate,
                'contact_conversion_rate': contact_conversion_rate,

                # Chatbot metrics
                'avg_response_time_ms': ChatbotRepository.get_average_response_time() or 0,
                'response_time_stats': ChatbotRepository.get_response_time_stats() or {'min': 0, 'max': 0, 'avg': 0},
                'most_common_questions': [[row[0], row[1]] for row in (ChatbotRepository.get_most_common_questions(5) or [])],
                'recent_conversations': [conv.to_dict() for conv in (ChatbotRepository.get_recent_conversations(10) or [])],
                'conversations_by_day': [[str(row[0]), row[1]] for row in (ChatbotRepository.get_conversations_by_day(7) or [])],

                # Tráfico metrics
                'popular_pages': [[row[0], row[1]] for row in (PageViewRepository.get_popular_pages(5) or [])],
                'views_last_7_days': PageViewRepository.get_views_last_days(7) or 0,
                'views_by_day': [[str(row[0]), row[1]] for row in (PageViewRepository.get_views_by_day(7) or [])],
                'top_referrers': [[row[0], row[1]] for row in (PageViewRepository.get_top_referrers(5) or [])],
                'device_stats': PageViewRepository.get_device_stats() or {'mobile': 0, 'desktop': 0, 'total': 0, 'mobile_percentage': 0, 'desktop_percentage': 0},
                'hourly_traffic': [[int(row[0]), row[1]] for row in (PageViewRepository.get_hourly_traffic(1) or [])],

                # Contactos metrics
                'recent_contacts': [contact.to_dict() for contact in (ContactRepository.get_recent_contacts(5) or [])],
                'contacts_by_day': [[str(row[0]), row[1]] for row in (ContactRepository.get_contacts_by_day(7) or [])]
            }
        except Exception as e:
            current_app.logger.error(f'Error getting dashboard stats: {str(e)}')
            raise

class AuthService:
    """Servicio para autenticación JWT"""

    @staticmethod
    def generate_jwt(admin_user):
        """Generar JWT token para usuario admin"""
        expiration = datetime.utcnow() + timedelta(
            hours=current_app.config['JWT_EXPIRATION_HOURS']
        )

        payload = {
            'admin_id': admin_user.id,
            'username': admin_user.username,
            'exp': expiration,
            'iat': datetime.utcnow()
        }

        token = jwt.encode(
            payload,
            current_app.config['JWT_SECRET_KEY'],
            algorithm=current_app.config['JWT_ALGORITHM']
        )

        return token

    @staticmethod
    def verify_jwt(token):
        """Verificar y decodificar JWT token"""
        try:
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=[current_app.config['JWT_ALGORITHM']]
            )
            return payload, None
        except jwt.ExpiredSignatureError:
            return None, 'Token expirado'
        except jwt.InvalidTokenError:
            return None, 'Token inválido'

    @staticmethod
    def authenticate(username, password):
        """Autenticar usuario y generar token"""
        # Buscar usuario
        admin = AdminRepository.find_by_username(username)
        if not admin:
            return None, 'Credenciales inválidas'

        # Verificar password
        if not AdminRepository.verify_password(admin, password):
            return None, 'Credenciales inválidas'

        # Actualizar last_login
        AdminRepository.update_last_login(admin.id)

        # Generar JWT
        token = AuthService.generate_jwt(admin)

        return token, None
