from django.contrib import admin
from django.contrib import messages
from .models import *
from django.utils.safestring import mark_safe

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'status', 'created_at', 'views']
    list_filter = ['status', 'category', 'created_at']
    search_fields = ['title', 'content', 'short_description']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'created_at'
    filter_horizontal = ['tags']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'category', 'tags', 'status')
        }),
        ('Содержание', {
            'fields': ('short_description', 'content', 'image')
        }),
        ('Даты', {
            'fields': ('published_at',)
        }),
    )

@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'subcategories_count']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    
    def subcategories_count(self, obj):
        return obj.subcategories.count()
    subcategories_count.short_description = 'Подкатегорий'

@admin.register(ProductSubcategory)
class ProductSubcategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_active', 'products_count']
    list_filter = ['is_active', 'category']
    search_fields = ['name', 'description', 'category__name']
    prepopulated_fields = {'slug': ('name',)}
    
    def products_count(self, obj):
        return obj.products.count()
    products_count.short_description = 'Товаров'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['main_image_preview', 'name', 'get_category', 'subcategory', 'price', 'stock', 'stock_status_display', 'is_active', 'created_at']
    list_filter = ['is_active', 'subcategory__category', 'subcategory', 'created_at', 'stock']
    search_fields = ['name', 'short_description', 'full_description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['stock', 'price']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'subcategory', 'is_active')
        }),
        ('Цена и наличие', {
            'fields': ('price', 'stock')
        }),
        ('Описания', {
            'fields': ('short_description', 'full_description')
        }),
        ('Изображения', {
            'fields': ('main_image', 'additional_image_1', 'additional_image_2', 'additional_image_3',
                      'additional_image_4', 'additional_image_5', 'additional_image_6'),
            'description': 'Основное изображение обязательно. Дополнительные изображения (до 6 шт.) - опционально'
        }),
        ('Характеристики', {
            'fields': ('characteristics',),
            'classes': ('collapse',),
            'description': 'Введите характеристики в формате JSON. Пример: {"Производитель": "Технониколь", "Толщина": "50мм"}'
        }),
    )
    
    def get_category(self, obj):
        return obj.subcategory.category
    get_category.short_description = 'Категория'
    get_category.admin_order_field = 'subcategory__category'
    
    def stock_status_display(self, obj):
        if obj.stock <= 0:
            return '❌ Нет в наличии'
        elif obj.stock <= 5:
            return f'⚠️ Осталось {obj.stock} шт.'
        else:
            return f'✅ В наличии ({obj.stock} шт.)'
    stock_status_display.short_description = 'Статус наличия'
    
    def main_image_preview(self, obj):
        if obj.main_image:
            return mark_safe(f'<img src="{obj.main_image.url}" width="50" height="50" style="object-fit: cover; border-radius: 4px;" />')
        return 'Нет фото'
    main_image_preview.short_description = 'Фото'

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'get_full_subject_display', 'status', 'created_at']
    list_filter = ['status', 'subject_type', 'created_at']
    search_fields = ['name', 'email', 'message', 'custom_subject']
    readonly_fields = ['created_at', 'get_full_subject_display']
    
    fieldsets = (
        ('Контактная информация', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Содержание сообщения', {
            'fields': ('subject_type', 'custom_subject', 'message', 'get_full_subject_display')
        }),
        ('Статус', {
            'fields': ('status', 'created_at')
        }),
    )
    
    def get_full_subject_display(self, obj):
        return obj.get_full_subject()
    get_full_subject_display.short_description = 'Тема сообщения'
    
    def has_add_permission(self, request):
        return False  # Запрещаем добавление сообщений через админку
    




@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'quantity', 'customer_name', 'customer_phone', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['customer_name', 'customer_phone', 'customer_email', 'product__name']
    list_editable = ['status']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Информация о заказе', {
            'fields': ('product', 'quantity')
        }),
        ('Данные клиента', {
            'fields': ('customer_name', 'customer_phone', 'customer_email', 'comment')
        }),
        ('Доставка и оплата', {
            'fields': ('delivery_method', 'pickup_point', 'delivery_address', 'payment_method')
        }),
        ('Статус', {
            'fields': ('status', 'created_at')
        }),
    )
    



    actions = ['mark_as_completed']
    
    def mark_as_completed(self, request, queryset):
        """Массовая обработка заказов"""
        processed = 0
        errors = 0
        
        for order in queryset:
            if order.status == 'completed':
                errors += 1
                continue
            
            if order.product.stock >= order.quantity:
                order.status = 'completed'
                order.save()
                order.product.check_and_decrease_stock(order.quantity)
                processed += 1
            else:
                errors += 1
        
        if processed:
            self.message_user(request, f'✅ Успешно обработано {processed} заказов.')
        if errors:
            self.message_user(request, f'❌ Не удалось обработать {errors} заказов (недостаточно товара).', level='ERROR')
    
    mark_as_completed.short_description = 'Отметить выбранные заказы как "Обработан"'



    def save_model(self, request, obj, form, change):
        """Переопределяем сохранение в админке для проверки статуса"""
        if change and 'status' in form.changed_data and obj.status == 'completed':
            # Проверяем количество на складе
            if obj.product.stock < obj.quantity:
                messages.error(
                    request, 
                    f'Недостаточно товара "{obj.product.name}" на складе! '
                    f'В наличии: {obj.product.stock} шт., требуется: {obj.quantity} шт.'
                )
                return
        
        super().save_model(request, obj, form, change)
        
        # Если статус изменился на 'completed', списываем товар
        if change and 'status' in form.changed_data and obj.status == 'completed':
            if obj.product.check_and_decrease_stock(obj.quantity):
                messages.success(
                    request,
                    f'Заказ #{obj.id} обработан. Со склада списано {obj.quantity} шт. товара "{obj.product.name}". '
                    f'Остаток: {obj.product.stock} шт.'
                )
            else:
                messages.error(
                    request,
                    f'Ошибка! Недостаточно товара на складе. Заказ не может быть обработан.'
                )
