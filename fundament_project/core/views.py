from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from core.admin_custom.decorators import admin_required
from django.shortcuts import redirect
from .models import *
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.http import JsonResponse
from datetime import timedelta
from django.utils import timezone
from django.db import models
import json
import requests


def home(request):
    """Главная страница"""
    # 1. Получаем данные для отображения
    latest_news = Article.objects.filter(status='published').order_by('-created_at')[:9]
    popular_products = Product.objects.filter(is_active=True).order_by('-views')[:16]  # ← ИЗМЕНЕНО: топ-20
    main_categories = ProductCategory.objects.filter(is_active=True)[:8]
    
    # 2. Получаем ID популярных новостей
    popular_news_ids = Article.objects.filter(status='published')\
        .order_by('-views')[:12].values_list('id', flat=True)  # ← ИЗМЕНЕНО: топ-12
    
    # 3. Определяем ТЕКУЩЕЕ время
    now = timezone.now()
    
    # 4. ЛОГИКА ДЛЯ НОВОСТЕЙ (7 дней)
    news_time_threshold = now - timedelta(days=7)  # ← ИЗМЕНЕНО: 7 дней
    new_article_ids_home = []
    for article in latest_news:
        if article.created_at and article.created_at >= news_time_threshold:
            new_article_ids_home.append(article.id)
    
    # 5. ЛОГИКА ДЛЯ ТОВАРОВ (14 дней)
    products_time_threshold = now - timedelta(days=14)  # ← ИЗМЕНЕНО: 14 дней
    new_product_ids_home = []
    for product in popular_products:
        if product.created_at and product.created_at >= products_time_threshold:
            new_product_ids_home.append(product.id)

    # 6. ID популярных товаров (топ-20 по просмотрам)
    popular_product_ids_home = popular_products.values_list('id', flat=True)[:16]  # ← ИЗМЕНЕНО: топ-20
    
    context = {
        'title': 'Главная - Информационная система "Фундамент"',
        'latest_news': latest_news,
        'popular_products': popular_products,
        'main_categories': main_categories,
        'popular_news_ids': list(popular_news_ids),
        'new_article_ids_home': new_article_ids_home,
        'new_product_ids_home': new_product_ids_home,
        'popular_product_ids_home': list(popular_product_ids_home),
        'page': 'home',
    }
    return render(request, 'core/home.html', context)


def news_list(request):
    """Список всех новостей с фильтрацией и сортировкой"""
    # Получаем все опубликованные новости
    news_list = Article.objects.filter(status='published')
    
    # Поиск по названию и описанию
    search_query = request.GET.get('search', '')
    if search_query:
        news_list = news_list.filter(
            Q(title__icontains=search_query) |
            Q(short_description__icontains=search_query) |
            Q(content__icontains=search_query)
        )
    
    # Фильтрация по категории
    category_slug = request.GET.get('category', '')
    if category_slug:
        news_list = news_list.filter(category__slug=category_slug)
    
    # Фильтрация по тегам
    tags_query = request.GET.get('tags', '')
    if tags_query:
        tags_list = tags_query.split(',')
        news_list = news_list.filter(tags__slug__in=tags_list).distinct()
    
    # Фильтрация по периоду
    period = request.GET.get('period', '')
    now = timezone.now()
    if period == 'day':
        day_ago = now - timedelta(days=1)
        news_list = news_list.filter(created_at__gte=day_ago)
    elif period == 'week':
        week_ago = now - timedelta(days=7)
        news_list = news_list.filter(created_at__gte=week_ago)
    elif period == 'month':
        month_ago = now - timedelta(days=30)
        news_list = news_list.filter(created_at__gte=month_ago)
    elif period == 'year':
        year_ago = now - timedelta(days=365)
        news_list = news_list.filter(created_at__gte=year_ago)
    
    # Сортировка
    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'oldest':
        news_list = news_list.order_by('created_at')
    elif sort_by == 'popular':
        news_list = news_list.order_by('-views', '-created_at')
    else:  # newest (по умолчанию)
        news_list = news_list.order_by('-created_at')
    
    # Получаем все категории для фильтра
    categories = Category.objects.annotate(
        article_count=models.Count('article', filter=models.Q(article__status='published'))
    ).filter(article_count__gt=0)
    
    # Получаем все теги для фильтра
    tags = Tag.objects.annotate(
        article_count=models.Count('article', filter=models.Q(article__status='published'))
    ).filter(article_count__gt=0).order_by('-article_count', 'name')
    
    # Получаем ID 12 самых популярных новостей (по просмотрам)
    popular_news_ids = Article.objects.filter(status='published')\
        .order_by('-views')[:12].values_list('id', flat=True)  # ← ИЗМЕНЕНО: топ-12
    
    # Пагинация - но мы будем использовать ее только для получения всех страниц
    paginator = Paginator(news_list, 9)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Получаем ВСЕ новости из пагинатора (все страницы)
    all_news_on_page = []
    for page_num in paginator.page_range:
        page = paginator.page(page_num)
        all_news_on_page.extend(page.object_list)
    
    # Определяем новинки (за последние 7 дней)
    now = timezone.now()
    news_time_threshold = now - timedelta(days=7)  # ← ИЗМЕНЕНО: 7 дней
    
    # Создаем список ID новинок для ВСЕХ новостей на всех страницах
    new_article_ids = []
    for article in all_news_on_page:
        if article.created_at and article.created_at >= news_time_threshold:
            new_article_ids.append(article.id)
    
    # Подготовка данных для шаблона
    selected_tags = tags_query.split(',') if tags_query else []
    
    # !!! ИСПРАВЛЕНИЕ: ТОЧНО КАК В КАТАЛОГЕ
    # Проверка наличия активных фильтров
    has_active_filters = any([
        search_query,
        category_slug,
        tags_query,
        period,
        request.GET.get('sort')  # любой sort, включая 'newest'
    ])
    
    context = {
        'title': 'Новости строительства',
        'page_obj': page_obj,
        'all_news': all_news_on_page,
        'categories': categories,
        'tags': tags,
        'selected_tags': selected_tags,
        'has_active_filters': has_active_filters,
        'total_news': Article.objects.filter(status='published').count(),
        'popular_news_ids': list(popular_news_ids),
        'new_article_ids': new_article_ids,
        'page': 'news',
    }
    return render(request, 'core/news/list_news.html', context)

def news_detail(request, slug):
    """Детальная страница новости"""
    article = get_object_or_404(Article, slug=slug, status='published')
    article.increment_views()

    now = timezone.now()
    
    # ЛОГИКА ДЛЯ НОВИНКИ (7 дней)
    news_time_threshold = now - timedelta(days=7)  # ← ИЗМЕНЕНО: 7 дней
    is_new = article.created_at and article.created_at >= news_time_threshold
    
    # ЛОГИКА ДЛЯ ПОПУЛЯРНЫХ (топ-12 по просмотрам)
    popular_news_ids = Article.objects.filter(status='published')\
        .order_by('-views')[:12].values_list('id', flat=True)  # ← ИЗМЕНЕНО: топ-12
    is_popular = article.id in popular_news_ids
    
    # Похожие новости (по категории)
    similar_articles = Article.objects.filter(
        status='published',
        category=article.category
    ).exclude(id=article.id).order_by('-created_at')[:3]
    
    # ОБНОВЛЕННАЯ ЛОГИКА ДЛЯ "Вам также может понравиться"
    recommended_articles = []
    used_ids = {article.id}  # Исключаем текущую статью
    
    # Функция для получения случайной новости
    def get_random_article(exclude_ids):
        available_articles = Article.objects.filter(status='published')\
            .exclude(id__in=exclude_ids)
        if available_articles.exists():
            return available_articles.order_by('?').first()
        return None
    
    # 1. Самая популярная новость (или случайная, если нет подходящей)
    popular_articles = Article.objects.filter(status='published').exclude(id=article.id).order_by('-views')
    if popular_articles.exists():
        most_popular = popular_articles.first()
        recommended_articles.append(most_popular)
        used_ids.add(most_popular.id)
    else:
        # Если нет популярных, берем случайную
        random_article = get_random_article(used_ids)
        if random_article:
            recommended_articles.append(random_article)
            used_ids.add(random_article.id)
    
    # 2. Самая новая новость (или случайная, если нет подходящей)
    newest_articles = Article.objects.filter(status='published').exclude(id__in=used_ids).order_by('-created_at')
    if newest_articles.exists():
        most_new = newest_articles.first()
        recommended_articles.append(most_new)
        used_ids.add(most_new.id)
    else:
        # Если нет новых, берем случайную
        random_article = get_random_article(used_ids)
        if random_article:
            recommended_articles.append(random_article)
            used_ids.add(random_article.id)
    
    # 3. Случайная новость из такой же категории (или просто случайная)
    if article.category:
        same_category_articles = Article.objects.filter(
            status='published',
            category=article.category
        ).exclude(id__in=used_ids)
        
        if same_category_articles.exists():
            random_category_article = same_category_articles.order_by('?').first()
            if random_category_article:
                recommended_articles.append(random_category_article)
                used_ids.add(random_category_article.id)
    
    # 4. Случайная новость (любая, кроме уже выбранных)
    # Если еще не набрали 4 новости, добираем случайными
    while len(recommended_articles) < 4:
        random_article = get_random_article(used_ids)
        if random_article:
            recommended_articles.append(random_article)
            used_ids.add(random_article.id)
        else:
            break  # Если больше нет доступных новостей
    
    # Ограничиваем 4 новостями
    recommended_articles = recommended_articles[:4]
    
    # ВАЖНО: Определяем ID новинок для ВСЕХ статей (включая рекомендованные)
    # ТАКАЯ ЖЕ ЛОГИКА КАК В LIST_NEWS И HOME
    new_article_ids = []
    # Создаем список всех статей для проверки (текущая + рекомендованные)
    all_articles_for_check = [article] + recommended_articles
    for art in all_articles_for_check:
        if art.created_at and art.created_at >= news_time_threshold:
            new_article_ids.append(art.id)
    
    # Предыдущая/следующая статья
    prev_article = Article.objects.filter(
        status='published',
        created_at__lt=article.created_at
    ).order_by('-created_at').first()
    
    next_article = Article.objects.filter(
        status='published',
        created_at__gt=article.created_at
    ).order_by('created_at').first()
    
    context = {
        'title': article.title,
        'article': article,
        'similar_articles': similar_articles,
        'recommended_news': recommended_articles,
        'prev_article': prev_article,
        'next_article': next_article,
        'page': 'news',
        'is_new': is_new,
        'is_popular': is_popular,
        'popular_news_ids': list(popular_news_ids),  # ID топ-12 популярных
        'new_article_ids': new_article_ids,  # ID новинок (за 7 дней)
        'now': now,  # Текущее время для шаблона
    }
    return render(request, 'core/news/detail_news.html', context)



def catalog_home(request):
    categories = ProductCategory.objects.filter(is_active=True)
    total_products = Product.objects.filter(is_active=True).count()
    latest_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]

    # Добавляем количество товаров для каждой категории
    categories_with_count = []
    for category in categories:
        products_count = Product.objects.filter(
            subcategory__category=category,
            is_active=True
        ).count()
        categories_with_count.append({
            'obj': category,
            'products_count': products_count
        })

    # Базовый запрос для всех товаров (без фильтрации для "Последние поступления")
    all_products_base = Product.objects.filter(is_active=True)
    
    # Базовый запрос для фильтрации
    filtered_products = Product.objects.filter(is_active=True)
    
    # Применение фильтров
    search_query = request.GET.get('search', '')
    if search_query:
        filtered_products = filtered_products.filter(
            Q(name__icontains=search_query) |
            Q(short_description__icontains=search_query) |
            Q(full_description__icontains=search_query)
        )
    
    # Фильтрация по категории
    category_slug = request.GET.get('category', '')
    if category_slug:
        filtered_products = filtered_products.filter(subcategory__category__slug=category_slug)
    
    # Фильтрация по цене
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    if price_min:
        try:
            filtered_products = filtered_products.filter(price__gte=float(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            filtered_products = filtered_products.filter(price__lte=float(price_max))
        except ValueError:
            pass
    
    # Сортировка
    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'oldest':
        filtered_products = filtered_products.order_by('created_at')
    elif sort_by == 'popular':
        filtered_products = filtered_products.order_by('-views', '-created_at')
    elif sort_by == 'price_asc':
        filtered_products = filtered_products.order_by('price')
    elif sort_by == 'price_desc':
        filtered_products = filtered_products.order_by('-price')
    else:  # newest (по умолчанию)
        filtered_products = filtered_products.order_by('-created_at')
    
    # Подсчет отфильтрованных товаров
    filtered_products_count = filtered_products.count()
    
    # Для отображения без фильтров (категории и последние поступления)
    all_products = all_products_base.order_by('-created_at')
    
    now = timezone.now()
    products_time_threshold = now - timedelta(days=14)  # ← ИЗМЕНЕНО: 14 дней
    
    # ID новинок для latest_products
    new_product_ids_latest = []
    for product in latest_products:
        if product.created_at and product.created_at >= products_time_threshold:
            new_product_ids_latest.append(product.id)
    
    # ID новинок для всех товаров (без фильтрации)
    new_product_ids_all = []
    for product in all_products:
        if product.created_at and product.created_at >= products_time_threshold:
            new_product_ids_all.append(product.id)
    
    # ID новинок для отфильтрованных товаров
    new_product_ids_filtered = []
    for product in filtered_products:
        if product.created_at and product.created_at >= products_time_threshold:
            new_product_ids_filtered.append(product.id)
    
    # ID популярных товаров
    popular_product_ids = Product.objects.filter(
        is_active=True
    ).order_by('-views').values_list('id', flat=True)[:20]  # ← ИЗМЕНЕНО: топ-20
    
    # Проверка наличия активных фильтров
    has_active_filters = any([
        search_query,
        category_slug,
        price_min,
        price_max,
        request.GET.get('sort')
    ])
    
    # Переменная для отображения товаров в секции "Все товары"
    if has_active_filters:
        display_products = filtered_products
        new_product_ids_display = new_product_ids_filtered
    else:
        display_products = all_products
        new_product_ids_display = new_product_ids_all
    
    context = {
        'title': 'Каталог строительных материалов',
        'categories': categories,  # <-- ОСТАВЛЯЕМ для обратной совместимости
        'categories_with_count': categories_with_count,  # <-- ЭТО НУЖНО ДЛЯ КОЛИЧЕСТВА ТОВАРОВ
        'latest_products': latest_products,
        'all_products': all_products,
        'display_products': display_products,
        'all_products_count': total_products,
        'filtered_products_count': filtered_products_count,
        'total_products': total_products,
        'page': 'catalog',
        'new_product_ids_latest': new_product_ids_latest,
        'new_product_ids_all': new_product_ids_display,
        'popular_product_ids': list(popular_product_ids),
        'has_active_filters': has_active_filters,
    }
    return render(request, 'core/catalog/list_catalog.html', context)







def product_category(request, slug):
    category = get_object_or_404(ProductCategory, slug=slug, is_active=True)
    subcategories = category.subcategories.filter(is_active=True)
    products = Product.objects.filter(subcategory__in=subcategories, is_active=True)
    
    # ========== ФИЛЬТРАЦИЯ И СОРТИРОВКА ==========
    # Получаем параметры для проверки активных фильтров
    sort_by = request.GET.get('sort', 'newest')
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    
    # Сортировка
    if sort_by == 'oldest':
        products = products.order_by('created_at')
    elif sort_by == 'popular':
        products = products.order_by('-views', '-created_at')
    elif sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    else:  # newest (по умолчанию)
        products = products.order_by('-created_at')
    
    # Фильтр по цене
    if price_min:
        try:
            products = products.filter(price__gte=float(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            products = products.filter(price__lte=float(price_max))
        except ValueError:
            pass
    
    # Проверка наличия активных фильтров - ИСПРАВЛЕНО
    # Теперь сортировка считается активным фильтром, если она выбрана (включая 'newest')
    has_active_filters = any([
        price_min,
        price_max,
        request.GET.get('sort') is not None  # ИСПРАВЛЕНО: проверяем наличие параметра sort в URL
    ])
    
    # Пагинация - показываем по 12 товаров на странице
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # ЛОГИКА НОВИНОК (14 дней)
    now = timezone.now()
    products_time_threshold = now - timedelta(days=14)  # ← ИЗМЕНЕНО: 14 дней
    new_product_ids = []
    for product in page_obj:
        if product.created_at and product.created_at >= products_time_threshold:
            new_product_ids.append(product.id)
    
    # ЛОГИКА ПОПУЛЯРНЫХ (топ-20 по просмотрам)
    popular_product_ids = Product.objects.filter(
        is_active=True
    ).order_by('-views').values_list('id', flat=True)[:20]  # ← ИЗМЕНЕНО: топ-20
    
    context = {
        'title': category.name,
        'category': category,
        'subcategories': subcategories,
        'page_obj': page_obj,
        'new_product_ids': new_product_ids,
        'popular_product_ids': list(popular_product_ids),
        'has_active_filters': has_active_filters,
        'page': 'catalog',
    }
    return render(request, 'core/catalog/category_catalog.html', context)



def product_subcategory(request, category_slug, subcategory_slug):
    """Страница подкатегории товаров"""
    category = get_object_or_404(ProductCategory, slug=category_slug, is_active=True)
    subcategory = get_object_or_404(ProductSubcategory, slug=subcategory_slug, 
                                   category=category, is_active=True)
    products = Product.objects.filter(subcategory=subcategory, is_active=True)
    
    # ========== ФИЛЬТРАЦИЯ И СОРТИРОВКА ==========
    # Получаем параметры для проверки активных фильтров
    sort_by = request.GET.get('sort', 'newest')
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    
    # Сортировка
    if sort_by == 'oldest':
        products = products.order_by('created_at')
    elif sort_by == 'popular':
        products = products.order_by('-views', '-created_at')
    elif sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    else:  # newest (по умолчанию)
        products = products.order_by('-created_at')
    
    # Фильтр по цене
    if price_min:
        try:
            products = products.filter(price__gte=float(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            products = products.filter(price__lte=float(price_max))
        except ValueError:
            pass
    
    # Проверка наличия активных фильтров - ИСПРАВЛЕНО
    has_active_filters = any([
        price_min,
        price_max,
        request.GET.get('sort') is not None  # проверяем наличие параметра sort в URL
    ])
    
    # Пагинация - показываем по 12 товаров на странице
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # ЛОГИКА НОВИНОК (14 дней) - как в catalog_home
    now = timezone.now()
    products_time_threshold = now - timedelta(days=14)  # ← ИЗМЕНЕНО: 14 дней
    new_product_ids = []
    for product in page_obj:
        if product.created_at and product.created_at >= products_time_threshold:
            new_product_ids.append(product.id)
    
    # ЛОГИКА ПОПУЛЯРНЫХ (топ-20 по просмотрам) - как в catalog_home
    popular_product_ids = Product.objects.filter(
        is_active=True
    ).order_by('-views').values_list('id', flat=True)[:20]  # ← ИЗМЕНЕНО: топ-20
    
    context = {
        'title': f"{category.name} → {subcategory.name}",
        'category': category,
        'subcategory': subcategory,
        'page_obj': page_obj,
        'new_product_ids': new_product_ids,
        'popular_product_ids': list(popular_product_ids),
        'has_active_filters': has_active_filters,
        'page': 'catalog',
    }
    return render(request, 'core/catalog/subcategory_catalog.html', context)



def product_detail(request, slug):
    from django.db.models import Q
    from datetime import timedelta
    from django.utils import timezone

    product = get_object_or_404(Product, slug=slug, is_active=True)
    product.increment_views()

    now = timezone.now()
    products_time_threshold = now - timedelta(days=14)  # ← ИЗМЕНЕНО: 14 дней
    is_new = product.created_at and product.created_at >= products_time_threshold
    
    popular_product_ids = list(Product.objects.filter(is_active=True).order_by('-views').values_list('id', flat=True)[:20])  # ← ИЗМЕНЕНО: топ-20
    is_popular = product.id in popular_product_ids

    # --- ЛОГИКА РЕКОМЕНДАЦИЙ ---
    recommended_products = []
    used_ids = {product.id}

    def get_random_products(queryset, limit=1):
        available = queryset.filter(is_active=True).exclude(id__in=used_ids)
        if available.exists():
            chosen = list(available.order_by('?')[:limit])
            for p in chosen:
                used_ids.add(p.id)
            return chosen
        return []

    if product.subcategory:
        same_subcat = get_random_products(
            Product.objects.filter(subcategory=product.subcategory),
            limit=4
        )
        recommended_products.extend(same_subcat)

    if len(recommended_products) < 4 and product.category:
        needed = 4 - len(recommended_products)
        same_cat = get_random_products(
            Product.objects.filter(subcategory__category=product.category),
            limit=needed
        )
        recommended_products.extend(same_cat)

    if len(recommended_products) < 4:
        needed = 4 - len(recommended_products)
        popular = get_random_products(
            Product.objects.filter(is_active=True).order_by('-views'),
            limit=needed
        )
        recommended_products.extend(popular)

    if len(recommended_products) < 4:
        needed = 4 - len(recommended_products)
        newest = get_random_products(
            Product.objects.filter(is_active=True).order_by('-created_at'),
            limit=needed
        )
        recommended_products.extend(newest)

    recommended_products = recommended_products[:4]
    
    new_product_ids_recommended = []
    popular_product_ids_recommended = []
    for rec_product in recommended_products:
        if rec_product.created_at and rec_product.created_at >= products_time_threshold:
            new_product_ids_recommended.append(rec_product.id)
        if rec_product.id in popular_product_ids:
            popular_product_ids_recommended.append(rec_product.id)

    context = {
        'title': product.name,
        'product': product,
        'is_new': is_new,
        'is_popular': is_popular,
        'recommended_products': recommended_products,
        'new_product_ids_recommended': new_product_ids_recommended,
        'popular_product_ids_recommended': popular_product_ids_recommended,
        'page': 'catalog',
    }
    return render(request, 'core/catalog/detail_catalog.html', context)



def search(request):
    """Поиск по сайту"""
    query = request.GET.get('q', '')
    results = []
    new_product_ids = []
    popular_product_ids = []
    new_article_ids = []
    popular_news_ids = []
    
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(short_description__icontains=query) |
            Q(full_description__icontains=query),
            is_active=True
        )[:10]
        
        articles = Article.objects.filter(
            Q(title__icontains=query) |
            Q(short_description__icontains=query) |
            Q(content__icontains=query),
            status='published'
        )[:10]
        
        # Определяем новинки и популярные товары
        now = timezone.now()
        products_time_threshold = now - timedelta(days=14)  # ← ИЗМЕНЕНО: 14 дней
        for product in products:
            if product.created_at and product.created_at >= products_time_threshold:
                new_product_ids.append(product.id)
        
        popular_product_ids = list(products.values_list('id', flat=True)[:20])  # ← ИЗМЕНЕНО: топ-20
        
        # Определяем новинки и популярные новости
        news_time_threshold = now - timedelta(days=7)  # ← ИЗМЕНЕНО: 7 дней
        for article in articles:
            if article.created_at and article.created_at >= news_time_threshold:
                new_article_ids.append(article.id)
        
        popular_news_ids = list(Article.objects.filter(status='published').order_by('-views')[:12].values_list('id', flat=True))  # ← ИЗМЕНЕНО: топ-12
        
        results = {
            'products': products,
            'articles': articles,
        }
    
    context = {
        'title': f'Результаты поиска: {query}',
        'query': query,
        'results': results,
        'new_product_ids': new_product_ids,
        'popular_product_ids': popular_product_ids,
        'new_article_ids': new_article_ids,
        'popular_news_ids': popular_news_ids,
        'page': 'search',
    }
    return render(request, 'core/search.html', context)


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import  ContactMessage, Product, Order

def contacts(request):
    """Страница контактов"""
    if request.method == 'POST':
        subject_type = request.POST.get('subject_type')
        
        # Если это заказ товара
        if subject_type == 'order':
            product_id = request.POST.get('product_id')
            quantity = request.POST.get('quantity', 1)
            delivery_method = request.POST.get('delivery_method', 'pickup')
            pickup_point = request.POST.get('pickup_point', '')
            delivery_address = request.POST.get('delivery_address', '')
            payment_method = request.POST.get('payment_method', 'cash')
            order_comment = request.POST.get('order_comment', '')
            
            # Проверяем, что товар выбран
            if not product_id:
                return redirect('/contacts/?success=0&error=no_product')
            
            try:
                product = Product.objects.get(id=product_id, is_active=True)
                
                # Создаем заказ
                order = Order.objects.create(
                    product=product,
                    quantity=quantity,
                    customer_name=request.POST.get('name'),
                    customer_phone=request.POST.get('phone', ''),
                    customer_email=request.POST.get('email'),
                    comment=order_comment,
                    delivery_method=delivery_method,
                    pickup_point=pickup_point if delivery_method == 'pickup' else None,
                    delivery_address=delivery_address if delivery_method == 'delivery' else None,
                    payment_method=payment_method,
                    status='new'
                )
                
                return redirect('/contacts/?success=1&type=order')
                
            except Product.DoesNotExist:
                return redirect('/contacts/?success=0&error=product_not_found')
        
        # Обычное сообщение
        else:
            name = request.POST.get('name')
            email = request.POST.get('email')
            phone = request.POST.get('phone')
            custom_subject = request.POST.get('custom_subject', '')
            message = request.POST.get('message')
            
            # Проверка обязательных полей
            if not all([name, email, phone, message]):
                return redirect('/contacts/?success=0&error=required_fields')
            
            ContactMessage.objects.create(
                name=name,
                email=email,
                phone=phone,
                subject_type=subject_type,
                custom_subject=custom_subject,
                message=message,
            )
            
            return redirect('/contacts/?success=1&type=message')
    
    # GET запрос - получаем параметр product из URL (если перешли со страницы товара)
    pre_selected_product_id = request.GET.get('product')
    pre_selected_product = None
    
    if pre_selected_product_id:
        try:
            pre_selected_product = Product.objects.get(id=pre_selected_product_id, is_active=True)
        except Product.DoesNotExist:
            pass
    
    settings = None 

    context = {
        'title': 'Контакты',
        'settings': settings,
        'page': 'contacts',
        'pre_selected_product': pre_selected_product,
    }
    return render(request, 'core/contacts.html', context)
















import requests
import json
import re
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import Product

# Хранилище истории диалогов
chat_sessions = {}

def clean_ai_response(text):
    """Очистка ответа ИИ от мусора"""
    text = re.sub(r'<a[^>]*>', '', text)
    text = re.sub(r'</a>', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'ваш[_ ]?сайт', 'наш сайт', text, flags=re.IGNORECASE)
    text = re.sub(r'https?://[^\s]+', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_mentioned_products(response_text, products_info):
    """Извлекает из ответа ИИ названия товаров, которые он упомянул"""
    mentioned = []
    response_lower = response_text.lower()
    
    # Сортируем товары по длине названия (сначала длинные, чтобы не было ложных срабатываний)
    sorted_products = sorted(products_info, key=lambda x: len(x['name']), reverse=True)
    
    for p in sorted_products:
        name_lower = p['name'].lower()
        # Точное совпадение названия
        if name_lower in response_lower:
            if p not in mentioned:
                mentioned.append(p)
        # Поиск по ключевым словам из названия
        else:
            words = name_lower.split()
            # Если в названии есть уникальное слово (длиннее 4 букв)
            for word in words:
                if len(word) > 4 and word in response_lower:
                    if p not in mentioned:
                        mentioned.append(p)
                    break
    
    return mentioned

@csrf_exempt
@require_http_methods(["POST"])
def ai_chat(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')
        
        if not user_message:
            return JsonResponse({'error': 'Сообщение не может быть пустым'}, status=400)
        
        history = chat_sessions.get(session_id, [])
        
        # ========== УЛУЧШЕННЫЙ ПОИСК ТОВАРОВ ==========
        # Всегда берем свежие товары из БД, игнорируя кэш
        products = []
        
        # 1. Пробуем найти по ключевым словам
        search_terms = []
        words = user_message.lower().split()
        
        for word in words:
            if len(word) > 2:  # Убрал стоп-слова, ищем по любым словам длиннее 2 букв
                search_terms.append(word)
        
        if search_terms:
            from django.db.models import Q
            query_filter = Q()
            for term in search_terms[:4]:
                query_filter |= Q(name__icontains=term) | Q(short_description__icontains=term)
            products = list(Product.objects.filter(query_filter, is_active=True)[:12])
        
        # 2. Если ничего не нашли - берем последние 12 добавленных товаров!
        if not products:
            products = list(Product.objects.filter(is_active=True).order_by('-id')[:12])
            # Или по-твоему: products = list(Product.objects.filter(is_active=True).order_by('-views')[:12])
        
        # Формируем информацию о товарах для ИИ
        products_info = []
        for p in products:
            products_info.append({
                'id': p.id,
                'name': p.name,
                'price': float(p.price),
                'price_str': f"{p.price:,.0f}".replace(',', ' '),
                'in_stock': p.stock > 0,
                'stock': p.stock,
                'url': p.get_absolute_url(),
                'description': p.short_description[:150] if p.short_description else ''
            })
        
        
        history_text = "\n".join(history[-8:]) if history else ""
        products_json = json.dumps(products_info, ensure_ascii=False)
        
        prompt = f"""Ты - эксперт-консультант по строительству. Отвечай на вопросы пользователя развернуто и полезно.

ИСТОРИЯ ДИАЛОГА:
{history_text}

ДОСТУПНЫЕ ТОВАРЫ В КАТАЛОГЕ:
{products_json}

ВОПРОС ПОЛЬЗОВАТЕЛЯ: {user_message}

ПРАВИЛА ОТВЕТА:
1. Отвечай на русском языке, развернуто, но по делу
2. Если вопрос является общим - дай полезный ответ, советы, рекомендации
3. Если хочешь предложить товар - просто напиши его название и цену
4. Если товара нет в наличии - предложи оставить заявку
5. Будь дружелюбным, используй смайлики
6. НЕ используй Markdown ссылки, НЕ пиши "ваш сайт" или подобное
- ТЫ МОЖЕШЬ ПРЕДЛАГАТЬ ТОЛЬКО ТЕ ТОВАРЫ, КОТОРЫЕ ПЕРЕЧИСЛЕНЫ НИЖЕ В СПИСКЕ "ДОСТУПНЫЕ ТОВАРЫ"
- ЕСЛИ ПОДХОДЯЩЕГО ТОВАРА НЕТ В СПИСКЕ - СКАЖИ "К сожалению, этого товара сейчас нет в наличии"
- НЕ ПРИДУМЫВАЙ СВОИ ТОВАРЫ. НЕ ИСПОЛЬЗУЙ ПРИМЕРЫ ИЗ СВОЕЙ БАЗЫ ЗНАНИЙ.

ОТВЕТ:"""

        try:
            response = requests.post(
                settings.OLLAMA_API_URL,
                json={
                    'model': settings.OLLAMA_MODEL,
                    'prompt': prompt,
                    'stream': False,
                    'options': {
                        'temperature': 0.8,
                        'num_predict': 2000,
                    }
                },
                timeout=None
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result.get('response', '').strip()
                response_text = clean_ai_response(response_text)
                
                if not response_text or len(response_text) < 20:
                    response_text = "🔨 По вашему запросу я подготовил информацию. Посмотрите товары ниже."
            else:
                response_text = "🔨 По вашему запросу я подготовил информацию. Посмотрите товары ниже."
                
        except Exception as e:
            print(f"Ollama error: {e}")
            response_text = "🔨 По вашему запросу я подготовил информацию. Посмотрите товары ниже."
        
        # Извлекаем товары, которые ИИ упомянул в ответе
        mentioned_products = extract_mentioned_products(response_text, products_info)
        
        # Если ИИ упомянул товары - показываем их
        if mentioned_products:
            response_text += f"\n\n📦 **Товары из каталога:**\n"
            for p in mentioned_products:
                stock_text = "✅ В наличии" if p['in_stock'] else "❌ Нет в наличии"
                response_text += f"\n• [{p['name']}]({p['url']}) — {p['price_str']} ₽ ({stock_text})"
                if not p['in_stock']:
                    response_text += " — можно оставить заявку"
            response_text += "\n\n💡 Нажмите на название товара для подробной информации."
        # Если не упомянул, но товары есть - показываем до 6 штук
        elif products_info:
            response_text += f"\n\n📦 **Товары из каталога:**\n"
            for p in products_info[:6]:
                stock_text = "✅ В наличии" if p['in_stock'] else "❌ Нет в наличии"
                response_text += f"\n• [{p['name']}]({p['url']}) — {p['price_str']} ₽ ({stock_text})"
                if not p['in_stock']:
                    response_text += " — можно оставить заявку"
            response_text += "\n\n💡 Нажмите на название товара для подробной информации."
        
        history.append(f"Пользователь: {user_message}")
        history.append(f"Ассистент: {response_text[:800]}")
        if len(history) > 12:
            history = history[-12:]
        chat_sessions[session_id] = history
        
        return JsonResponse({'response': response_text, 'session_id': session_id})
        
    except Exception as e:
        print(f"General error: {e}")
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def clear_chat_history(request):
    try:
        data = json.loads(request.body)
        session_id = data.get('session_id', 'default')
        if session_id in chat_sessions:
            del chat_sessions[session_id]
        return JsonResponse({'status': 'cleared'})
    except:
        return JsonResponse({'status': 'error'}, status=400)


@require_http_methods(["GET"])
def ai_check(request):
    return JsonResponse({'status': 'available', 'model': settings.OLLAMA_MODEL})















def about(request):
    """Страница "О нас" """

    settings = None
    
    products_count = Product.objects.filter(is_active=True).count()
    articles_count = Article.objects.filter(status='published').count()
    categories_count = ProductCategory.objects.filter(is_active=True).count()
    total_records = products_count + articles_count  
    
    context = {
        'title': 'О нас',
        'settings': settings,
        'page': 'about',
        'products_count': products_count,
        'articles_count': articles_count,
        'categories_count': categories_count,
        'total_records': total_records,
    }
    return render(request, 'core/about.html', context)




# ==================== ТЕГИ ====================
@admin_required
def tag_list(request):
    """Список тегов"""
    tags = Tag.objects.all().order_by('name')
    
    search = request.GET.get('search', '')
    if search:
        tags = tags.filter(name__icontains=search)
    
    context = {
        'title': 'Теги',
        'tags': tags,
        'search': search,
        'active_menu': 'tags',
    }
    return render(request, 'admin_custom/tags/list.html', context)


@admin_required
def tag_create(request):
    """Создание тега"""
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        
        # Автоматическая генерация slug если пусто
        if not slug:
            from django.utils.text import slugify
            slug = slugify(name)
        
        tag = Tag.objects.create(
            name=name,
            slug=slug
        )
        messages.success(request, f'✅ Тег "{tag.name}" создан!')
        return redirect('custom_admin:tag_list')
    
    context = {
        'title': 'Создать тег',
        'active_menu': 'tags',
    }
    return render(request, 'admin_custom/tags/form.html', context)


@admin_required
def tag_edit(request, pk):
    """Редактирование тега"""
    tag = get_object_or_404(Tag, pk=pk)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        slug = request.POST.get('slug')
        
        if not slug:
            from django.utils.text import slugify
            slug = slugify(name)
        
        tag.name = name
        tag.slug = slug
        tag.save()
        
        messages.success(request, f'✅ Тег "{tag.name}" обновлен!')
        return redirect('custom_admin:tag_list')
    
    context = {
        'title': 'Редактировать тег',
        'tag': tag,
        'active_menu': 'tags',
    }
    return render(request, 'admin_custom/tags/form.html', context)


@admin_required
def tag_delete(request, pk):
    """Удаление тега"""
    tag = get_object_or_404(Tag, pk=pk)
    
    if request.method == 'POST':
        name = tag.name
        tag.delete()
        messages.success(request, f'✅ Тег "{name}" удален!')
        return redirect('custom_admin:tag_list')
    
    context = {
        'title': 'Удалить тег',
        'tag': tag,
        'active_menu': 'tags',
    }
    return render(request, 'admin_custom/tags/delete.html', context)