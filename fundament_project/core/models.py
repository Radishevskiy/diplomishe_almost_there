from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
import os


class Category(models.Model):
    """Категория для новостей"""
    name = models.CharField(max_length=300, verbose_name="Название")
    slug = models.SlugField(max_length=300, unique=True, verbose_name="URL")
    description = models.TextField(blank=True, verbose_name="Описание")
    is_active = models.BooleanField(default=True, verbose_name="Активна")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('category_detail', args=[self.slug])


class Tag(models.Model):
    """Теги для связывания материалов"""
    name = models.CharField(max_length=50, unique=True, verbose_name="Название")
    slug = models.SlugField(max_length=50, unique=True, verbose_name="URL")
    
    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Article(models.Model):
    """Модель для новостей/статей"""
    STATUS_CHOICES = (
        ('draft', 'Черновик'),
        ('published', 'Опубликовано'),
    )
    
    title = models.CharField(max_length=300, verbose_name="Заголовок")
    slug = models.SlugField(max_length=300, unique=True, verbose_name="URL")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, 
                                 blank=True, verbose_name="Категория")
    short_description = models.TextField(verbose_name="Краткое описание")
    content = models.TextField(verbose_name="Содержание")
    image = models.ImageField(upload_to='news/articles/', verbose_name="Изображение",  # ← ИЗМЕНЕНО
                              blank=True, null=True)
    tags = models.ManyToManyField(Tag, blank=True, verbose_name="Теги")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, 
                              default='draft', verbose_name="Статус")
    views = models.PositiveIntegerField(default=0, verbose_name="Просмотры")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    published_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата публикации")
    
    class Meta:
        verbose_name = "Статья"
        verbose_name_plural = "Статьи"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('article_detail', args=[self.slug])
    
    def increment_views(self):
        self.views += 1
        self.save(update_fields=['views'])


class ProductCategory(models.Model):
    """Категория товаров"""
    name = models.CharField(max_length=300, verbose_name="Название")
    slug = models.SlugField(max_length=300, unique=True, verbose_name="URL")
    description = models.TextField(blank=True, verbose_name="Описание")
    image = models.ImageField(upload_to='catalog/catalog_category/', verbose_name="Изображение",  # ← ИЗМЕНЕНО
                              blank=True, null=True)
    is_active = models.BooleanField(default=True, verbose_name="Активна")
    
    class Meta:
        verbose_name = "Категория товаров"
        verbose_name_plural = "Категории товаров"
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('product_category', args=[self.slug])
    
    @property
    def subcategories(self):
        """Получить все подкатегории этой категории"""
        return ProductSubcategory.objects.filter(category=self, is_active=True)


class ProductSubcategory(models.Model):
    """Подкатегория товаров"""
    name = models.CharField(max_length=300, verbose_name="Название")
    slug = models.SlugField(max_length=300, unique=True, verbose_name="URL")
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, 
                                verbose_name="Категория", related_name='subcategories')
    description = models.TextField(blank=True, verbose_name="Описание")
    image = models.ImageField(upload_to='catalog/catalog_subcategory/', verbose_name="Изображение",  # ← ИЗМЕНЕНО
                              blank=True, null=True)
    is_active = models.BooleanField(default=True, verbose_name="Активна")
    
    class Meta:
        verbose_name = "Подкатегория товаров"
        verbose_name_plural = "Подкатегории товаров"
        ordering = ['name']
        unique_together = ['category', 'slug']
    
    def __str__(self):
        return f"{self.category.name} → {self.name}"
    
    def get_absolute_url(self):
        return reverse('product_subcategory', args=[self.category.slug, self.slug])


class Product(models.Model):
    """Модель товара/строительного материала"""
    name = models.CharField(max_length=300, verbose_name="Название")
    slug = models.SlugField(max_length=300, unique=True, verbose_name="URL")
    subcategory = models.ForeignKey(ProductSubcategory, on_delete=models.CASCADE, 
                                   related_name='products', verbose_name="Подкатегория")
    
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Стоимость (руб.)",
        help_text="Укажите стоимость в рублях"
    )
    
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Количество в наличии",
        help_text="Укажите количество товара на складе. 0 - товар отсутствует."
    )
    
    short_description = models.TextField(verbose_name="Краткое описание")
    full_description = models.TextField(verbose_name="Полное описание")
    main_image = models.ImageField(upload_to='catalog/product/', verbose_name="Основное изображение",  # ← ИЗМЕНЕНО
                              blank=True, null=True)
    
    # Дополнительные изображения (до 6)
    additional_image_1 = models.ImageField(upload_to='catalog/product_gallery/', blank=True, null=True, verbose_name="Доп. изображение 1")  # ← ИЗМЕНЕНО
    additional_image_2 = models.ImageField(upload_to='catalog/product_gallery/', blank=True, null=True, verbose_name="Доп. изображение 2")  # ← ИЗМЕНЕНО
    additional_image_3 = models.ImageField(upload_to='catalog/product_gallery/', blank=True, null=True, verbose_name="Доп. изображение 3")  # ← ИЗМЕНЕНО
    additional_image_4 = models.ImageField(upload_to='catalog/product_gallery/', blank=True, null=True, verbose_name="Доп. изображение 4")  # ← ИЗМЕНЕНО
    additional_image_5 = models.ImageField(upload_to='catalog/product_gallery/', blank=True, null=True, verbose_name="Доп. изображение 5")  # ← ИЗМЕНЕНО
    additional_image_6 = models.ImageField(upload_to='catalog/product_gallery/', blank=True, null=True, verbose_name="Доп. изображение 6")  # ← ИЗМЕНЕНО
    
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    views = models.PositiveIntegerField(default=0, verbose_name="Просмотры")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    characteristics = models.JSONField(default=dict, blank=True, null=True, verbose_name="Характеристики")
    
    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def increment_views(self):
        self.views += 1
        self.save(update_fields=['views'])
    
    def save(self, *args, **kwargs):
        if self.characteristics is None:
            self.characteristics = {}
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('product_detail', args=[self.slug])
    
    def get_main_image_url(self):
        if self.main_image and hasattr(self.main_image, 'url'):
            return self.main_image.url
        return '/static/images/no-image.jpg'
    
    def get_additional_images(self):
        """Получить список дополнительных изображений"""
        images = []
        for i in range(1, 7):
            field_name = f'additional_image_{i}'
            img = getattr(self, field_name)
            if img and hasattr(img, 'url') and img.url:
                images.append({
                    'url': img.url,
                    'alt': f"{self.name} - фото {i}"
                })
        return images
    
    def has_characteristics(self):
        return bool(self.characteristics)
    
    @property
    def category(self):
        return self.subcategory.category
    
    @property
    def formatted_price(self):
        return f"{self.price:,.2f}".replace(',', ' ').replace('.', ',')
    
    @property
    def in_stock(self):
        return self.stock > 0
    
    @property
    def stock_status(self):
        if self.stock <= 0:
            return "Нет в наличии"
        elif self.stock <= 5:
            return f"Осталось {self.stock} шт."
        else:
            return "В наличии"
    
    @property
    def stock_status_class(self):
        if self.stock <= 0:
            return "out-of-stock"
        elif self.stock <= 5:
            return "low-stock"
        else:
            return "in-stock"
    
    def decrement_stock(self, quantity=1):
        """Уменьшить количество товара при покупке"""
        if self.stock >= quantity:
            self.stock -= quantity
            self.save(update_fields=['stock'])
            return True
        return False
    
    def check_and_decrease_stock(self, requested_quantity):
        """
        Проверяет, можно ли списать товар со склада.
        Возвращает True и уменьшает количество, если достаточно.
        Возвращает False, если недостаточно.
        """
        if self.stock >= requested_quantity:
            self.stock -= requested_quantity
            self.save(update_fields=['stock'])
            return True
        return False


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', '🆕 Новый'),
        ('processing', '🔄 В обработке'),
        ('completed', '✅ Обработан'),
        ('cancelled', '❌ Отменен'),
    ]
    
    DELIVERY_CHOICES = [
        ('pickup', 'Самовывоз'),
        ('delivery', 'Доставка'),
    ]
    
    PAYMENT_CHOICES = [
        ('cash', 'Наличные'),
        ('card', 'Безналичная оплата'),
    ]
    
    PICKUP_POINTS = [
        ('pochta', 'Магазин на Почтовой, 17'),
        ('puchkovka', 'Магазин на Пучковке, 17А'),
        ('magistral', 'Магазин на Магистральном, 17'),
    ]
    
    product = models.ForeignKey('Product', on_delete=models.CASCADE, verbose_name="Товар")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    customer_name = models.CharField(max_length=300, verbose_name="Имя")
    customer_phone = models.CharField(max_length=20, verbose_name="Телефон")
    customer_email = models.EmailField(verbose_name="Email")
    comment = models.TextField(blank=True, verbose_name="Комментарий к заказу")
    
    delivery_method = models.CharField(max_length=20, choices=DELIVERY_CHOICES, default='pickup', verbose_name="Способ получения")
    pickup_point = models.CharField(max_length=50, choices=PICKUP_POINTS, blank=True, null=True, verbose_name="Пункт самовывоза")
    delivery_address = models.TextField(blank=True, null=True, verbose_name="Адрес доставки")
    
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='cash', verbose_name="Способ оплаты")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.product.name} x{self.quantity}"
    
    @property
    def total_price(self):
        return self.product.price * self.quantity
    
    @property
    def total_price_formatted(self):
        return f"{self.total_price:,.0f}".replace(',', ' ') + " ₽"


class ContactMessage(models.Model):
    """Модель для сообщений из формы обратной связи"""
    STATUS_CHOICES = (
        ('new', 'Новое'),
        ('read', 'Прочитано'),
        ('answered', 'Отвечено'),
    )
    
    SUBJECT_CHOICES = (
        ('general', 'Общий вопрос'),
        ('catalog', 'Вопрос по каталогу'),
        ('news', 'Вопрос по новостям'),
        ('material', 'Предложение материала'),
        ('error', 'Сообщение об ошибке'),
        ('cooperation', 'Сотрудничество'),
        ('advertisement', 'Реклама на сайте'),
        ('other', 'Другое'),
    )
    
    name = models.CharField(max_length=300, verbose_name="Имя")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    subject_type = models.CharField(max_length=20, choices=SUBJECT_CHOICES, 
                                    default='general', verbose_name="Тема сообщения")
    custom_subject = models.CharField(max_length=200, blank=True, verbose_name="Своя тема")
    message = models.TextField(verbose_name="Сообщение")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, 
                              default='new', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.get_subject_type_display()}"
    
    def get_full_subject(self):
        """Получить полную тему (выбранную или пользовательскую)"""
        if self.subject_type == 'other' and self.custom_subject:
            return f"Другое: {self.custom_subject}"
        return self.get_subject_type_display()