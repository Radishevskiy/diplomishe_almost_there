# admin_custom/decorators.py
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def admin_required(view_func):
    """Декоратор для проверки прав администратора"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, '❌ Необходимо авторизоваться')
            return redirect('custom_admin:login')
        
        if not request.user.is_staff and not request.user.is_superuser:
            messages.error(request, '❌ У вас нет прав доступа к админ-панели')
            return redirect('home')
        
        return view_func(request, *args, **kwargs)
    return wrapper