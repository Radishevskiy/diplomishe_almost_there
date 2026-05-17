# admin_custom/views.py
from django.shortcuts import render, redirect, get_object_or_404, reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import timedelta
from django.core.paginator import Paginator
from .decorators import admin_required
import re

from ..models import (
    Article, Category, Tag, Product, ProductCategory, 
    ProductSubcategory, Order, ContactMessage
)


# ========== ТРАНСЛИТЕРАЦИЯ (РУССКИЙ → ЛАТИНИЦА) ==========
def slugify_rus(text):
    """Переводит русский текст в латиницу для URL"""
    if not text:
        return ''
    
    ru = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    en = "abvgdeyozhziyklmnoprstufhtschshsch'y'euyua"
    
    result = []
    for ch in text.lower():
        if ch in ru:
            idx = ru.index(ch)
            result.append(en[idx])
        elif ch == ' ':
            result.append('-')
        elif ch.isalnum():
            result.append(ch)
        else:
            result.append('-')
    
    slug = ''.join(result)
    slug = re.sub(r'-+', '-', slug)
    slug = slug.strip('-')
    
    replacements = {
        'ё': 'yo', 'й': 'y', 'ъ': '', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya'
    }
    for old, new in replacements.items():
        slug = slug.replace(old, new)
    
    return slug


def make_unique_slug(model, name, pk=None):
    """Генерирует уникальный slug"""
    base_slug = slugify_rus(name)
    if not base_slug:
        return ''
    slug = base_slug
    counter = 1
    while model.objects.filter(slug=slug).exclude(pk=pk if pk else None).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug


def admin_login(request):
    """Страница входа в админ-панель"""
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('custom_admin:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and (user.is_staff or user.is_superuser):
            login(request, user)
            messages.success(request, f'✅ Добро пожаловать, {user.username}!')
            return redirect('custom_admin:dashboard')
        else:
            messages.error(request, '❌ Неверные данные или недостаточно прав')
    
    return render(request, 'admin_custom/login.html', {'title': 'Вход в админ-панель'})


def admin_logout(request):
    """Выход из админ-панели"""
    logout(request)
    messages.info(request, '👋 Вы вышли из админ-панели')
    return redirect('custom_admin:login')


@admin_required
def dashboard(request):
    """Главная страница дашборда"""
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)
    
    # ===== ВЫРУЧКА ЗА МЕСЯЦ =====
    month_ago = now - timedelta(days=30)
    monthly_revenue = sum(
        order.total_price 
        for order in Order.objects.filter(
            status='completed', 
            created_at__gte=month_ago
        )
    )
    
    stats = {
        'articles': {
            'total': Article.objects.count(),
            'published': Article.objects.filter(status='published').count(),
            'draft': Article.objects.filter(status='draft').count(),
            'today': Article.objects.filter(created_at__gte=today_start).count(),
            'week': Article.objects.filter(created_at__gte=week_ago).count(),
            'views': Article.objects.aggregate(total=Sum('views'))['total'] or 0,
        },
        'products': {
            'total': Product.objects.count(),
            'active': Product.objects.filter(is_active=True).count(),
            'inactive': Product.objects.filter(is_active=False).count(),
            'low_stock': Product.objects.filter(stock__lte=5, stock__gt=0).count(),
            'out_stock': Product.objects.filter(stock=0).count(),
            'today': Product.objects.filter(created_at__gte=today_start).count(),
            'views': Product.objects.aggregate(total=Sum('views'))['total'] or 0,
        },
        'orders': {
            'total': Order.objects.count(),
            'new': Order.objects.filter(status='new').count(),
            'processing': Order.objects.filter(status='processing').count(),
            'completed': Order.objects.filter(status='completed').count(),
            'cancelled': Order.objects.filter(status='cancelled').count(),
            'today': Order.objects.filter(created_at__gte=today_start).count(),
        },
        'messages': {
            'total': ContactMessage.objects.count(),
            'new': ContactMessage.objects.filter(status='new').count(),
            'read': ContactMessage.objects.filter(status='read').count(),
            'answered': ContactMessage.objects.filter(status='answered').count(),
        }
    }
    
    chart_data = []
    for i in range(6, -1, -1):
        day = now - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        chart_data.append({
            'date': day.strftime('%d.%m'),
            'articles': Article.objects.filter(created_at__gte=day_start, created_at__lt=day_end).count(),
            'products': Product.objects.filter(created_at__gte=day_start, created_at__lt=day_end).count(),
            'orders': Order.objects.filter(created_at__gte=day_start, created_at__lt=day_end).count(),
        })
    
    context = {
        'title': 'Дашборд',
        'stats': stats,
        'monthly_revenue': monthly_revenue,  # ← ИЗМЕНЕНО
        'chart_data': chart_data,
        'recent_articles': Article.objects.order_by('-created_at')[:5],
        'recent_products': Product.objects.order_by('-created_at')[:5],
        'recent_orders': Order.objects.order_by('-created_at')[:5],
        'recent_messages': ContactMessage.objects.order_by('-created_at')[:5],
        'popular_articles': Article.objects.filter(status='published').order_by('-views')[:5],
        'popular_products': Product.objects.filter(is_active=True).order_by('-views')[:5],
        'active_menu': 'dashboard',
    }
    return render(request, 'admin_custom/dashboard.html', context)


# ==================== СТАТЬИ ====================
@admin_required
def article_list(request):
    articles = Article.objects.all().order_by('-created_at')
    search = request.GET.get('search', '')
    if search:
        articles = articles.filter(Q(title__icontains=search) | Q(content__icontains=search))
    status = request.GET.get('status', '')
    if status:
        articles = articles.filter(status=status)
    paginator = Paginator(articles, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    return render(request, 'admin_custom/articles/list.html', {
        'title': 'Статьи', 'page_obj': page_obj, 'search': search,
        'status_filter': status, 'active_menu': 'articles',
    })


@admin_required
def article_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        slug = request.POST.get('slug', '')
        
        if not slug:
            slug = make_unique_slug(Article, title)
        
        article = Article.objects.create(
            title=title,
            slug=slug,
            category_id=request.POST.get('category') or None,
            short_description=request.POST.get('short_description'),
            content=request.POST.get('content'),
            status=request.POST.get('status'),
        )
        if request.FILES.get('image'):
            article.image = request.FILES.get('image')
            article.save()
        article.tags.set(request.POST.getlist('tags'))
        messages.success(request, f'✅ Статья "{article.title}" создана!')
        return redirect('custom_admin:article_list')
    
    return render(request, 'admin_custom/articles/form.html', {
        'title': 'Создать статью', 'categories': Category.objects.all(),
        'tags': Tag.objects.all(), 'active_menu': 'articles',
    })


@admin_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        title = request.POST.get('title')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(Article, title, pk=pk)
        
        article.title = title
        article.slug = slug
        article.category_id = request.POST.get('category') or None
        article.short_description = request.POST.get('short_description')
        article.content = request.POST.get('content')
        article.status = request.POST.get('status')
        if request.FILES.get('image'):
            article.image = request.FILES.get('image')
        article.save()
        article.tags.set(request.POST.getlist('tags'))
        messages.success(request, f'✅ Статья "{article.title}" обновлена!')
        return redirect('custom_admin:article_list')
    
    return render(request, 'admin_custom/articles/form.html', {
        'title': 'Редактировать статью', 'article': article,
        'categories': Category.objects.all(), 'tags': Tag.objects.all(),
        'active_menu': 'articles',
    })


@admin_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        title = article.title
        article.delete()
        messages.success(request, f'✅ Статья "{title}" удалена!')
        return redirect('custom_admin:article_list')
    
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить статью', 'object': article, 'type_name': 'статью',
        'cancel_url': reverse('custom_admin:article_list'), 'active_menu': 'articles',
    })


# ==================== ТОВАРЫ ====================
@admin_required
def product_list(request):
    products = Product.objects.all().order_by('-created_at')
    search = request.GET.get('search', '')
    if search:
        products = products.filter(name__icontains=search)
    status = request.GET.get('status', '')
    if status == 'active':
        products = products.filter(is_active=True)
    elif status == 'inactive':
        products = products.filter(is_active=False)
    low_stock = request.GET.get('low_stock', '')
    if low_stock == 'yes':
        products = products.filter(stock__lte=5, stock__gt=0)
    elif low_stock == 'out':
        products = products.filter(stock=0)
    
    paginator = Paginator(products, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    return render(request, 'admin_custom/products/list.html', {
        'title': 'Товары', 'page_obj': page_obj, 'search': search,
        'status_filter': status, 'low_stock_filter': low_stock, 'active_menu': 'products',
    })


@admin_required
def product_create(request):
    if request.method == 'POST':
        # Получаем характеристики из JSON поля
        characteristics = {}
        characteristics_raw = request.POST.get('characteristics', '')
        if characteristics_raw:
            try:
                import json
                characteristics = json.loads(characteristics_raw)
            except json.JSONDecodeError:
                messages.error(request, '❌ Ошибка в формате JSON характеристик!')
                # Возвращаем обратно на форму с заполненными данными
                return render(request, 'admin_custom/products/form.html', {
                    'title': 'Создать товар',
                    'subcategories': ProductSubcategory.objects.filter(is_active=True),
                    'active_menu': 'products',
                    'form_data': request.POST,
                })
        
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(Product, name)
        
        product = Product.objects.create(
            name=name,
            slug=slug,
            subcategory_id=request.POST.get('subcategory'),
            price=request.POST.get('price'),
            stock=request.POST.get('stock', 0),
            short_description=request.POST.get('short_description'),
            full_description=request.POST.get('full_description'),
            is_active=request.POST.get('is_active') == 'on',
            characteristics=characteristics,  # Сохраняем JSON
        )
        
        if request.FILES.get('main_image'):
            product.main_image = request.FILES.get('main_image')
        
        for i in range(1, 7):
            if request.FILES.get(f'additional_image_{i}'):
                setattr(product, f'additional_image_{i}', request.FILES.get(f'additional_image_{i}'))
        
        product.save()
        messages.success(request, f'✅ Товар "{product.name}" создан!')
        return redirect('custom_admin:product_list')
    
    return render(request, 'admin_custom/products/form.html', {
        'title': 'Создать товар',
        'subcategories': ProductSubcategory.objects.filter(is_active=True),
        'active_menu': 'products',
    })


@admin_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        # Получаем характеристики из JSON поля
        characteristics = {}
        characteristics_raw = request.POST.get('characteristics', '')
        if characteristics_raw:
            try:
                import json
                characteristics = json.loads(characteristics_raw)
            except json.JSONDecodeError as e:
                messages.error(request, f'❌ Ошибка в формате JSON: {str(e)}')
                return render(request, 'admin_custom/products/form.html', {
                    'title': 'Редактировать товар',
                    'product': product,
                    'subcategories': ProductSubcategory.objects.filter(is_active=True),
                    'characteristics_json': json.dumps(product.characteristics, ensure_ascii=False, indent=4) if product.characteristics else '',
                    'active_menu': 'products',
                })
        
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(Product, name, pk=pk)
        
        product.name = name
        product.slug = slug
        product.subcategory_id = request.POST.get('subcategory')
        product.price = request.POST.get('price')
        product.stock = request.POST.get('stock', 0)
        product.short_description = request.POST.get('short_description')
        product.full_description = request.POST.get('full_description')
        product.is_active = request.POST.get('is_active') == 'on'
        product.characteristics = characteristics
        
        if request.FILES.get('main_image'):
            product.main_image = request.FILES.get('main_image')
        
        for i in range(1, 7):
            if request.FILES.get(f'additional_image_{i}'):
                setattr(product, f'additional_image_{i}', request.FILES.get(f'additional_image_{i}'))
        
        product.save()
        messages.success(request, f'✅ Товар "{product.name}" обновлен!')
        return redirect('custom_admin:product_list')
    
    # Преобразуем характеристики в JSON строку с ДВОЙНЫМИ кавычками
    import json
    characteristics_json = ''
    if product.characteristics:
        # Используем json.dumps с ensure_ascii=False для русских букв
        characteristics_json = json.dumps(product.characteristics, ensure_ascii=False, indent=4)
        # Убеждаемся что кавычки двойные
        characteristics_json = characteristics_json.replace("'", '"')
    
    return render(request, 'admin_custom/products/form.html', {
        'title': 'Редактировать товар',
        'product': product,
        'subcategories': ProductSubcategory.objects.filter(is_active=True),
        'characteristics_json': characteristics_json,
        'active_menu': 'products',
    })


@admin_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        name = product.name
        product.delete()
        messages.success(request, f'✅ Товар "{name}" удален!')
        return redirect('custom_admin:product_list')
    
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить товар', 'object': product, 'type_name': 'товар',
        'cancel_url': reverse('custom_admin:product_list'), 'active_menu': 'products',
    })


# ==================== КАТЕГОРИИ СТАТЕЙ ====================
@admin_required
def category_list(request):
    categories = Category.objects.all().order_by('name')
    search = request.GET.get('search', '')
    if search:
        categories = categories.filter(name__icontains=search)
    return render(request, 'admin_custom/categories/list.html', {
        'title': 'Категории статей', 'categories': categories, 'search': search,
        'active_menu': 'categories',
    })


@admin_required
def category_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(Category, name)
        
        category = Category.objects.create(
            name=name,
            slug=slug,
            description=request.POST.get('description', ''),
            is_active=request.POST.get('is_active') == 'on',
        )
        messages.success(request, f'✅ Категория "{category.name}" создана!')
        return redirect('custom_admin:category_list')
    return render(request, 'admin_custom/categories/form.html', {
        'title': 'Создать категорию', 'active_menu': 'categories',
    })


@admin_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(Category, name, pk=pk)
        
        category.name = name
        category.slug = slug
        category.description = request.POST.get('description', '')
        category.is_active = request.POST.get('is_active') == 'on'
        category.save()
        messages.success(request, f'✅ Категория "{category.name}" обновлена!')
        return redirect('custom_admin:category_list')
    return render(request, 'admin_custom/categories/form.html', {
        'title': 'Редактировать категорию', 'category': category, 'active_menu': 'categories',
    })


@admin_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.success(request, f'✅ Категория "{name}" удалена!')
        return redirect('custom_admin:category_list')
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить категорию', 'object': category, 'type_name': 'категорию',
        'cancel_url': reverse('custom_admin:category_list'), 'active_menu': 'categories',
    })


# ==================== КАТЕГОРИИ ТОВАРОВ ====================
@admin_required
def product_category_list(request):
    return render(request, 'admin_custom/product_categories/list.html', {
        'title': 'Категории товаров', 'categories': ProductCategory.objects.all().order_by('name'),
        'active_menu': 'product_categories',
    })


@admin_required
def product_category_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(ProductCategory, name)
        
        category = ProductCategory.objects.create(
            name=name,
            slug=slug,
            description=request.POST.get('description', ''),
            is_active=request.POST.get('is_active') == 'on',
        )
        if request.FILES.get('image'):
            category.image = request.FILES.get('image')
            category.save()
        messages.success(request, f'✅ Категория товаров "{category.name}" создана!')
        return redirect('custom_admin:product_category_list')
    return render(request, 'admin_custom/product_categories/form.html', {
        'title': 'Создать категорию товаров', 'active_menu': 'product_categories',
    })


@admin_required
def product_category_edit(request, pk):
    category = get_object_or_404(ProductCategory, pk=pk)
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(ProductCategory, name, pk=pk)
        
        category.name = name
        category.slug = slug
        category.description = request.POST.get('description', '')
        category.is_active = request.POST.get('is_active') == 'on'
        if request.FILES.get('image'):
            category.image = request.FILES.get('image')
        category.save()
        messages.success(request, f'✅ Категория товаров "{category.name}" обновлена!')
        return redirect('custom_admin:product_category_list')
    return render(request, 'admin_custom/product_categories/form.html', {
        'title': 'Редактировать категорию товаров', 'category': category,
        'active_menu': 'product_categories',
    })


@admin_required
def product_category_delete(request, pk):
    category = get_object_or_404(ProductCategory, pk=pk)
    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.success(request, f'✅ Категория товаров "{name}" удалена!')
        return redirect('custom_admin:product_category_list')
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить категорию товаров', 'object': category, 'type_name': 'категорию товаров',
        'cancel_url': reverse('custom_admin:product_category_list'), 'active_menu': 'product_categories',
    })


# ==================== ПОДКАТЕГОРИИ ТОВАРОВ ====================
@admin_required
def subcategory_list(request):
    subcategories = ProductSubcategory.objects.all().order_by('category__name', 'name')
    search = request.GET.get('search', '')
    if search:
        subcategories = subcategories.filter(name__icontains=search)
    return render(request, 'admin_custom/subcategories/list.html', {
        'title': 'Подкатегории товаров', 'subcategories': subcategories, 'search': search,
        'active_menu': 'subcategories',
    })


@admin_required
def subcategory_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(ProductSubcategory, name)
        
        subcategory = ProductSubcategory.objects.create(
            name=name,
            slug=slug,
            category_id=request.POST.get('category'),
            description=request.POST.get('description', ''),
            is_active=request.POST.get('is_active') == 'on',
        )
        if request.FILES.get('image'):
            subcategory.image = request.FILES.get('image')
            subcategory.save()
        messages.success(request, f'✅ Подкатегория "{subcategory.name}" создана!')
        return redirect('custom_admin:subcategory_list')
    return render(request, 'admin_custom/subcategories/form.html', {
        'title': 'Создать подкатегорию', 'categories': ProductCategory.objects.filter(is_active=True),
        'active_menu': 'subcategories',
    })


@admin_required
def subcategory_edit(request, pk):
    subcategory = get_object_or_404(ProductSubcategory, pk=pk)
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(ProductSubcategory, name, pk=pk)
        
        subcategory.name = name
        subcategory.slug = slug
        subcategory.category_id = request.POST.get('category')
        subcategory.description = request.POST.get('description', '')
        subcategory.is_active = request.POST.get('is_active') == 'on'
        if request.FILES.get('image'):
            subcategory.image = request.FILES.get('image')
        subcategory.save()
        messages.success(request, f'✅ Подкатегория "{subcategory.name}" обновлена!')
        return redirect('custom_admin:subcategory_list')
    return render(request, 'admin_custom/subcategories/form.html', {
        'title': 'Редактировать подкатегорию', 'subcategory': subcategory,
        'categories': ProductCategory.objects.filter(is_active=True), 'active_menu': 'subcategories',
    })


@admin_required
def subcategory_delete(request, pk):
    subcategory = get_object_or_404(ProductSubcategory, pk=pk)
    if request.method == 'POST':
        name = subcategory.name
        subcategory.delete()
        messages.success(request, f'✅ Подкатегория "{name}" удалена!')
        return redirect('custom_admin:subcategory_list')
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить подкатегорию', 'object': subcategory, 'type_name': 'подкатегорию',
        'cancel_url': reverse('custom_admin:subcategory_list'), 'active_menu': 'subcategories',
    })


# ==================== ЗАКАЗЫ ====================
@admin_required
def order_list(request):
    orders = Order.objects.all().order_by('-created_at')
    status = request.GET.get('status', '')
    if status:
        orders = orders.filter(status=status)
    search = request.GET.get('search', '')
    if search:
        orders = orders.filter(
            Q(customer_name__icontains=search) | Q(customer_phone__icontains=search) | Q(product__name__icontains=search)
        )
    paginator = Paginator(orders, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'admin_custom/orders/list.html', {
        'title': 'Заказы', 'page_obj': page_obj, 'status_filter': status, 'search': search,
        'active_menu': 'orders',
    })


@admin_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    
    if request.method == 'POST':
        # Сохраняем старые данные для проверки изменений
        old_data = {
            'status': order.status,
            'customer_name': order.customer_name,
            'customer_phone': order.customer_phone,
            'customer_email': order.customer_email,
            'delivery_method': order.delivery_method,
            'payment_method': order.payment_method,
            'quantity': order.quantity,
            'pickup_point': order.pickup_point,
            'delivery_address': order.delivery_address,
            'comment': order.comment,
        }
        
        # Сохраняем все редактируемые поля
        order.customer_name = request.POST.get('customer_name')
        order.customer_phone = request.POST.get('customer_phone')
        order.customer_email = request.POST.get('customer_email')
        order.delivery_method = request.POST.get('delivery_method')
        order.payment_method = request.POST.get('payment_method')
        order.comment = request.POST.get('comment', '')
        
        # Количество
        new_quantity = int(request.POST.get('quantity', order.quantity))
        if new_quantity != order.quantity:
            order.quantity = new_quantity
        
        # Пункт самовывоза или адрес доставки
        pickup_point = request.POST.get('pickup_point')
        delivery_address = request.POST.get('delivery_address')
        
        if order.delivery_method == 'pickup':
            order.pickup_point = pickup_point
            order.delivery_address = ''
        else:
            order.delivery_address = delivery_address
            order.pickup_point = ''
        
        # Получаем новый статус
        new_status = request.POST.get('status')
        old_status = old_data['status']
        
        # Проверяем, можно ли изменить статус на "completed"
        if new_status == 'completed' and order.quantity > order.product.stock:
            messages.error(request, f'❌ Нельзя изменить статус на "Обработан"! Количество товара в заказе ({order.quantity}) превышает остаток на складе ({order.product.stock}).')
            return redirect('custom_admin:order_detail', pk=pk)
        
        # Применяем новый статус
        if new_status and new_status != old_status:
            order.status = new_status
            # Списание товара при статусе completed
            if new_status == 'completed':
                if order.product.check_and_decrease_stock(order.quantity):
                    messages.success(request, f'✅ Заказ #{order.id} обработан. Товар списан со склада.')
                else:
                    messages.error(request, f'❌ Недостаточно товара "{order.product.name}" на складе!')
                    return redirect('custom_admin:order_detail', pk=pk)
        
        # Сохраняем заказ
        order.save()
        
        # Проверяем, изменилось ли что-то кроме статуса (если статус не менялся или не стал completed)
        any_field_changed = False
        for field, old_value in old_data.items():
            if field == 'status':
                continue  # Статус уже обработан выше
            current_value = getattr(order, field)
            if current_value != old_value:
                any_field_changed = True
                break
        
        # Если статус НЕ стал completed, но что-то изменилось (статус на другой или другие поля) → выводим "успешно обновлен"
        if new_status != 'completed' and (new_status != old_status or any_field_changed):
            messages.success(request, f'✅ Заказ #{order.id} успешно обновлен!')
        
        return redirect('custom_admin:order_list')
    
    return render(request, 'admin_custom/orders/detail.html', {
        'title': f'Заказ #{order.id}', 'order': order, 'active_menu': 'orders',
    })

@admin_required
def order_delete(request, pk):
    """Удаление заказа"""
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        order_id = order.id
        order.delete()
        messages.success(request, f'✅ Заказ #{order_id} удален!')
        return redirect('custom_admin:order_list')
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить заказ',
        'object': order,
        'type_name': 'заказ',
        'cancel_url': reverse('custom_admin:order_list'),
        'active_menu': 'orders',
    })





# ==================== СООБЩЕНИЯ ====================
@admin_required
def message_list(request):
    messages_qs = ContactMessage.objects.all().order_by('-created_at')
    status = request.GET.get('status', '')
    if status:
        messages_qs = messages_qs.filter(status=status)
    paginator = Paginator(messages_qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'admin_custom/messages/list.html', {
        'title': 'Сообщения', 'page_obj': page_obj, 'status_filter': status,
        'active_menu': 'messages',
    })


@admin_required
def message_detail(request, pk):
    message = get_object_or_404(ContactMessage, pk=pk)
    if message.status == 'new':
        message.status = 'read'
        message.save()
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status:
            message.status = new_status
            message.save()
            messages.success(request, f'✅ Статус сообщения обновлен!')
        return redirect('custom_admin:message_list')
    return render(request, 'admin_custom/messages/detail.html', {
        'title': f'Сообщение от {message.name}', 'message': message,
        'active_menu': 'messages',
    })


@admin_required
def message_delete(request, pk):
    """Удаление сообщения"""
    message = get_object_or_404(ContactMessage, pk=pk)
    if request.method == 'POST':
        name = message.name
        message.delete()
        messages.success(request, f'✅ Сообщение от "{name}" удалено!')
        return redirect('custom_admin:message_list')
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить сообщение',
        'object': message,
        'type_name': 'сообщение',
        'cancel_url': reverse('custom_admin:message_list'),
        'active_menu': 'messages',
    })



def get_sidebar_counts(request):
    return {
        'order_new_count': Order.objects.filter(status='new').count(),
        'message_new_count': ContactMessage.objects.filter(status='new').count(),
    }


# ==================== ТЕГИ ====================
@admin_required
def tag_list(request):
    tags = Tag.objects.all().order_by('name')
    search = request.GET.get('search', '')
    if search:
        tags = tags.filter(name__icontains=search)
    return render(request, 'admin_custom/tags/list.html', {
        'title': 'Теги', 'tags': tags, 'search': search, 'active_menu': 'tags',
    })


@admin_required
def tag_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(Tag, name)
        tag = Tag.objects.create(name=name, slug=slug)
        messages.success(request, f'✅ Тег "{tag.name}" создан!')
        return redirect('custom_admin:tag_list')
    return render(request, 'admin_custom/tags/form.html', {
        'title': 'Создать тег', 'active_menu': 'tags',
    })


@admin_required
def tag_edit(request, pk):
    tag = get_object_or_404(Tag, pk=pk)
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        if not slug:
            slug = make_unique_slug(Tag, name, pk=pk)
        tag.name = name
        tag.slug = slug
        tag.save()
        messages.success(request, f'✅ Тег "{tag.name}" обновлен!')
        return redirect('custom_admin:tag_list')
    return render(request, 'admin_custom/tags/form.html', {
        'title': 'Редактировать тег', 'tag': tag, 'active_menu': 'tags',
    })


@admin_required
def tag_delete(request, pk):
    tag = get_object_or_404(Tag, pk=pk)
    if request.method == 'POST':
        name = tag.name
        tag.delete()
        messages.success(request, f'✅ Тег "{name}" удален!')
        return redirect('custom_admin:tag_list')
    return render(request, 'admin_custom/delete_confirm.html', {
        'title': 'Удалить тег', 'object': tag, 'type_name': 'тег',
        'cancel_url': reverse('custom_admin:tag_list'), 'active_menu': 'tags',
    })