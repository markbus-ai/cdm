"""
Repositorios para acceso a datos
"""
from app.models.models import db, ContactSubmission, ChatbotConversation, PageView, AdminUser
from datetime import datetime, timedelta
import bcrypt

class ContactRepository:
    """Repositorio para gestionar contactos"""
    
    @staticmethod
    def create(name, email, message, ip_address=None, user_agent=None):
        """Crear un nuevo contacto"""
        contact = ContactSubmission(
            name=name,
            email=email,
            message=message,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(contact)
        db.session.commit()
        return contact
    
    @staticmethod
    def mark_email_sent(contact_id):
        """Marcar que el email fue enviado"""
        contact = ContactSubmission.query.get(contact_id)
        if contact:
            contact.email_sent = True
            db.session.commit()
        return contact
    
    @staticmethod
    def get_all(limit=100):
        """Obtener todos los contactos"""
        return ContactSubmission.query.order_by(
            ContactSubmission.created_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def get_by_date_range(start_date, end_date):
        """Obtener contactos por rango de fechas"""
        return ContactSubmission.query.filter(
            ContactSubmission.created_at >= start_date,
            ContactSubmission.created_at <= end_date
        ).order_by(ContactSubmission.created_at.desc()).all()
    
    @staticmethod
    def count_total():
        """Contar total de contactos"""
        return ContactSubmission.query.count()

    @staticmethod
    def get_contacts_by_day(days=7):
        """Obtener contactos agrupados por día"""
        start_date = datetime.utcnow() - timedelta(days=days)
        return db.session.query(
            db.func.date(ContactSubmission.created_at).label('date'),
            db.func.count(ContactSubmission.id).label('count')
        ).filter(
            ContactSubmission.created_at >= start_date
        ).group_by(
            db.func.date(ContactSubmission.created_at)
        ).order_by('date').all()

    @staticmethod
    def get_recent_contacts(limit=5):
        """Obtener contactos más recientes"""
        return ContactSubmission.query.order_by(
            ContactSubmission.created_at.desc()
        ).limit(limit).all()

class ChatbotRepository:
    """Repositorio para gestionar conversaciones del chatbot"""
    
    @staticmethod
    def create(session_id, user_message, bot_response, model_used=None, 
               ip_address=None, user_agent=None, response_time_ms=None):
        """Crear una nueva conversación"""
        conversation = ChatbotConversation(
            session_id=session_id,
            user_message=user_message,
            bot_response=bot_response,
            model_used=model_used,
            ip_address=ip_address,
            user_agent=user_agent,
            response_time_ms=response_time_ms
        )
        db.session.add(conversation)
        db.session.commit()
        return conversation
    
    @staticmethod
    def get_by_session(session_id, limit=50):
        """Obtener conversaciones por sesión"""
        return ChatbotConversation.query.filter_by(
            session_id=session_id
        ).order_by(ChatbotConversation.created_at.asc()).limit(limit).all()
    
    @staticmethod
    def get_all(limit=100):
        """Obtener todas las conversaciones"""
        return ChatbotConversation.query.order_by(
            ChatbotConversation.created_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def count_total():
        """Contar total de conversaciones"""
        return ChatbotConversation.query.count()
    
    @staticmethod
    def get_average_response_time():
        """Obtener tiempo promedio de respuesta"""
        result = db.session.query(
            db.func.avg(ChatbotConversation.response_time_ms)
        ).scalar()
        return result if result else 0

    @staticmethod
    def count_unique_sessions():
        """Contar sesiones únicas"""
        return db.session.query(
            db.func.count(db.func.distinct(ChatbotConversation.session_id))
        ).scalar()

    @staticmethod
    def get_conversations_by_day(days=7):
        """Obtener conversaciones agrupadas por día"""
        start_date = datetime.utcnow() - timedelta(days=days)
        return db.session.query(
            db.func.date(ChatbotConversation.created_at).label('date'),
            db.func.count(ChatbotConversation.id).label('count')
        ).filter(
            ChatbotConversation.created_at >= start_date
        ).group_by(
            db.func.date(ChatbotConversation.created_at)
        ).order_by('date').all()

    @staticmethod
    def get_most_common_questions(limit=5):
        """Obtener preguntas más frecuentes"""
        return db.session.query(
            ChatbotConversation.user_message,
            db.func.count(ChatbotConversation.id).label('count')
        ).group_by(
            ChatbotConversation.user_message
        ).order_by(
            db.desc('count')
        ).limit(limit).all()

    @staticmethod
    def get_recent_conversations(limit=10):
        """Obtener conversaciones recientes"""
        return ChatbotConversation.query.order_by(
            ChatbotConversation.created_at.desc()
        ).limit(limit).all()

    @staticmethod
    def get_response_time_stats():
        """Obtener estadísticas de tiempo de respuesta"""
        result = db.session.query(
            db.func.min(ChatbotConversation.response_time_ms).label('min'),
            db.func.max(ChatbotConversation.response_time_ms).label('max'),
            db.func.avg(ChatbotConversation.response_time_ms).label('avg')
        ).first()
        return {
            'min': result.min if result.min else 0,
            'max': result.max if result.max else 0,
            'avg': result.avg if result.avg else 0
        }

class PageViewRepository:
    """Repositorio para gestionar vistas de página"""
    
    @staticmethod
    def create(path, ip_address=None, user_agent=None, referrer=None):
        """Crear una nueva vista de página"""
        page_view = PageView(
            path=path,
            ip_address=ip_address,
            user_agent=user_agent,
            referrer=referrer
        )
        db.session.add(page_view)
        db.session.commit()
        return page_view
    
    @staticmethod
    def get_all(limit=100):
        """Obtener todas las vistas"""
        return PageView.query.order_by(
            PageView.created_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def count_total():
        """Contar total de vistas"""
        return PageView.query.count()
    
    @staticmethod
    def count_by_path(path):
        """Contar vistas por ruta"""
        return PageView.query.filter_by(path=path).count()
    
    @staticmethod
    def get_popular_pages(limit=10):
        """Obtener páginas más populares"""
        return db.session.query(
            PageView.path,
            db.func.count(PageView.id).label('count')
        ).group_by(PageView.path).order_by(
            db.desc('count')
        ).limit(limit).all()
    
    @staticmethod
    def get_views_last_days(days=7):
        """Obtener vistas de los últimos N días"""
        start_date = datetime.utcnow() - timedelta(days=days)
        return PageView.query.filter(
            PageView.created_at >= start_date
        ).count()

    @staticmethod
    def get_views_by_day(days=7):
        """Obtener vistas agrupadas por día"""
        start_date = datetime.utcnow() - timedelta(days=days)
        return db.session.query(
            db.func.date(PageView.created_at).label('date'),
            db.func.count(PageView.id).label('count')
        ).filter(
            PageView.created_at >= start_date
        ).group_by(
            db.func.date(PageView.created_at)
        ).order_by('date').all()

    @staticmethod
    def count_unique_visitors(days=7):
        """Contar visitantes únicos (por IP) en los últimos N días"""
        start_date = datetime.utcnow() - timedelta(days=days)
        return db.session.query(
            db.func.count(db.func.distinct(PageView.ip_address))
        ).filter(
            PageView.created_at >= start_date,
            PageView.ip_address.isnot(None)
        ).scalar()

    @staticmethod
    def get_top_referrers(limit=10):
        """Obtener referrers más comunes"""
        return db.session.query(
            PageView.referrer,
            db.func.count(PageView.id).label('count')
        ).filter(
            PageView.referrer.isnot(None),
            PageView.referrer != ''
        ).group_by(
            PageView.referrer
        ).order_by(
            db.desc('count')
        ).limit(limit).all()

    @staticmethod
    def get_device_stats():
        """Obtener estadísticas de dispositivos (mobile/desktop)"""
        from sqlalchemy import or_

        total = PageView.query.count()

        if total == 0:
            return {
                'mobile': 0,
                'desktop': 0,
                'total': 0,
                'mobile_percentage': 0,
                'desktop_percentage': 0
            }

        mobile_count = PageView.query.filter(
            or_(
                PageView.user_agent.like('%Mobile%'),
                PageView.user_agent.like('%Android%'),
                PageView.user_agent.like('%iPhone%')
            )
        ).count()
        desktop_count = total - mobile_count

        return {
            'mobile': mobile_count,
            'desktop': desktop_count,
            'total': total,
            'mobile_percentage': round((mobile_count / total * 100) if total > 0 else 0, 1),
            'desktop_percentage': round((desktop_count / total * 100) if total > 0 else 0, 1)
        }

    @staticmethod
    def get_hourly_traffic(days=1):
        """Obtener tráfico por hora del día"""
        start_date = datetime.utcnow() - timedelta(days=days)
        return db.session.query(
            db.func.extract('hour', PageView.created_at).label('hour'),
            db.func.count(PageView.id).label('count')
        ).filter(
            PageView.created_at >= start_date
        ).group_by(
            db.func.extract('hour', PageView.created_at)
        ).order_by('hour').all()

class AdminRepository:
    """Repositorio para gestionar usuarios administradores"""

    @staticmethod
    def create(username, password):
        """Crear un nuevo usuario administrador con password hasheado"""
        # Hash password con bcrypt
        password_hash = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt(rounds=12)
        ).decode('utf-8')

        admin = AdminUser(
            username=username,
            password_hash=password_hash
        )
        db.session.add(admin)
        db.session.commit()
        return admin

    @staticmethod
    def find_by_username(username):
        """Buscar admin por username"""
        return AdminUser.query.filter_by(
            username=username,
            is_active=True
        ).first()

    @staticmethod
    def verify_password(admin, password):
        """Verificar password contra hash"""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            admin.password_hash.encode('utf-8')
        )

    @staticmethod
    def update_last_login(admin_id):
        """Actualizar timestamp de último login"""
        admin = AdminUser.query.get(admin_id)
        if admin:
            admin.last_login = datetime.utcnow()
            db.session.commit()
        return admin

    @staticmethod
    def count_total():
        """Contar total de admins"""
        return AdminUser.query.filter_by(is_active=True).count()
