"""
Controlador para el panel de administración
"""
from flask import render_template, jsonify, current_app, request
from app.services.services import AnalyticsService
from app.repositories.repositories import ContactRepository, ChatbotRepository, PageViewRepository
from app.controllers.auth_controller import require_jwt_auth
from datetime import datetime, timedelta

class AdminController:
    """Controlador para el panel de administración"""
    
    @staticmethod
    @require_jwt_auth
    def dashboard():
        """Renderizar dashboard de administración"""
        return render_template('admin/dashboard.html')

    @staticmethod
    @require_jwt_auth
    def get_stats():
        """Obtener estadísticas generales"""
        try:
            stats = AnalyticsService.get_dashboard_stats()
            return jsonify({
                'success': True,
                'data': stats
            }), 200
        except Exception as e:
            current_app.logger.error(f'Error getting stats: {str(e)}')
            return jsonify({
                'success': False,
                'message': 'Error al obtener estadísticas'
            }), 500
    
    @staticmethod
    @require_jwt_auth
    def get_contacts():
        """Obtener lista de contactos"""
        try:
            limit = request.args.get('limit', 50, type=int)
            contacts = ContactRepository.get_all(limit=limit)
            
            return jsonify({
                'success': True,
                'data': [contact.to_dict() for contact in contacts]
            }), 200
        except Exception as e:
            current_app.logger.error(f'Error getting contacts: {str(e)}')
            return jsonify({
                'success': False,
                'message': 'Error al obtener contactos'
            }), 500
    
    @staticmethod
    @require_jwt_auth
    def get_conversations():
        """Obtener conversaciones del chatbot"""
        try:
            limit = request.args.get('limit', 100, type=int)
            conversations = ChatbotRepository.get_all(limit=limit)
            
            return jsonify({
                'success': True,
                'data': [conv.to_dict() for conv in conversations]
            }), 200
        except Exception as e:
            current_app.logger.error(f'Error getting conversations: {str(e)}')
            return jsonify({
                'success': False,
                'message': 'Error al obtener conversaciones'
            }), 500
    
    @staticmethod
    @require_jwt_auth
    def get_page_views():
        """Obtener vistas de página"""
        try:
            limit = request.args.get('limit', 100, type=int)
            page_views = PageViewRepository.get_all(limit=limit)
            
            return jsonify({
                'success': True,
                'data': [pv.to_dict() for pv in page_views]
            }), 200
        except Exception as e:
            current_app.logger.error(f'Error getting page views: {str(e)}')
            return jsonify({
                'success': False,
                'message': 'Error al obtener vistas'
            }), 500
    
    @staticmethod
    @require_jwt_auth
    def get_analytics_chart():
        """Obtener datos para gráficos de analytics"""
        try:
            days = request.args.get('days', 7, type=int)
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Obtener contactos por día
            contacts = ContactRepository.get_by_date_range(start_date, datetime.utcnow())
            
            # Agrupar por día
            contacts_by_day = {}
            for contact in contacts:
                day = contact.created_at.date().isoformat()
                contacts_by_day[day] = contacts_by_day.get(day, 0) + 1
            
            return jsonify({
                'success': True,
                'data': {
                    'contacts_by_day': contacts_by_day,
                    'popular_pages': [
                        {'path': path, 'count': count} 
                        for path, count in PageViewRepository.get_popular_pages(10)
                    ]
                }
            }), 200
        except Exception as e:
            current_app.logger.error(f'Error getting analytics: {str(e)}')
            return jsonify({
                'success': False,
                'message': 'Error al obtener analytics'
            }), 500
