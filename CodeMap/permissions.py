# permissions.py
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models import Q
from CodeMap.models import Profile

class RolePermissions:
    """Класс для проверки прав по ролям"""
    
    @staticmethod
    def has_permission(user, permission_name):
        """Проверяет, есть ли у пользователя право"""
        profile = getattr(user, 'profile', None)
        if not profile:
            return False
        
        # Клиенты могут только просматривать и покупать
        if profile.is_client:
            client_permissions = [
                'view_question', 'add_review', 'view_review',
                'add_cartitem', 'change_cartitem', 'delete_cartitem',
                'add_order', 'view_order',
            ]
            return permission_name in client_permissions
        
        # Сотрудники могут управлять товарами и заказами
        elif profile.is_employee:
            employee_permissions = [
                'view_question', 'add_question', 'change_question', 'delete_question',
                'add_review', 'view_review', 'delete_review',
                'add_cartitem', 'change_cartitem', 'delete_cartitem',
                'add_order', 'change_order', 'delete_order', 'view_order',
                'view_user',
            ]
            return permission_name in employee_permissions
        
        # Заведующие складом могут всё + поставки
        elif profile.is_warehouse_manager:
            return True  # Полные права
        
        return False
    
    @staticmethod
    def filter_queryset_by_role(user, queryset, model_name):
        """Фильтрует queryset в зависимости от роли"""
        profile = getattr(user, 'profile', None)
        if not profile:
            return queryset.none()
        
        if profile.is_client:
            # Клиенты видят только свои данные
            if model_name == 'Order':
                return queryset.filter(user=user)
            elif model_name == 'Question':
                return queryset.filter(in_stock=True)
            return queryset
        
        elif profile.is_employee:
            # Сотрудники видят всё кроме поставок
            if model_name in ['Supply', 'Supplier']:
                return queryset.none()
            return queryset
        
        elif profile.is_warehouse_manager:
            # Заведующие видят всё
            return queryset
        
        return queryset.none()