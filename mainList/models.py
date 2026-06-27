from django.db import models
from django.urls import reverse
from django.utils.text import slugify

# Create your models here.
class Akk(models.Model):
    name = models.CharField('Name', max_length=20)
    password = models.CharField("Password", max_length=50)
    email = models.CharField('Email', max_length=254)

    def __str__(self):
        return self.name
    
class Add(models.Model):
    email = models.CharField('Email', max_length=254)

    def __str__(self):
        return self.add
    
class Help(models.Model):
    name = models.CharField('Name', max_length=20)
    problem = models.CharField("Problem")
    email = models.CharField('Email', max_length=254)
    reason_hl = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.hl

class Ret(models.Model):
    name = models.CharField('Name', max_length=20)
    problem = models.CharField("Problem")
    email = models.CharField('Email', max_length=254)
    num = models.CharField("Num")
    reason = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.ret
    
class Cont(models.Model):
    name = models.CharField('name', max_length=20)
    subject= models.CharField("subject")
    email = models.CharField('Email', max_length=254)
    message = models.CharField('message')

class Category(models.Model):
    name = models.CharField('Название категории', max_length=100)
    slug = models.SlugField('Слаг', unique=True, blank=True)
    order = models.IntegerField('Порядок сортировки', default=0)
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('catalog') + f'?category={self.slug}'

class Product(models.Model):
    name = models.CharField('Название товара', max_length=200)
    slug = models.SlugField('Слаг', unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='Категория', related_name='products')
    price = models.IntegerField('Цена (в рублях)')
    description = models.TextField('Описание', max_length=500)
    in_stock = models.BooleanField('В наличии', default=True)
    image_url = models.URLField('URL изображения', max_length=500, blank=True, 
    help_text='Ссылка на изображение (если нет загруженного файла)')
    image = models.ImageField('Изображение', upload_to='products/', blank=True, null=True)
    is_new = models.BooleanField('Новинка', default=False)
    is_bestseller = models.BooleanField('Хит продаж', default=False)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)
    is_on_sale = models.BooleanField('Акционный товар', default=False, help_text='Отметьте, чтобы товар отображался на странице акций')
    sale_price = models.IntegerField('Цена по акции', blank=True, null=True, help_text='Оставьте пустым для автоматического расчета скидки 20%')
    discount_percent = models.IntegerField('Процент скидки', blank=True, null=True, help_text='Например: 30')
    
    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def get_display_image(self):
        """Возвращает URL изображения"""
        if self.image and hasattr(self.image, 'url') and self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return f"https://placehold.co/200x200/4f46e5/white?text={self.name[:15]}"
    
    def get_badge(self):
        """Возвращает текст бейджа для товара"""
        if self.is_new:
            return {'text': 'Новинка', 'color': '#10b981'}
        if self.is_bestseller:
            return {'text': 'Хит', 'color': '#f59e0b'}
        return None

class Cart(models.Model):
    user = models.OneToOneField('Akk', on_delete=models.CASCADE, null=True, blank=True, related_name='cart')
    session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart {self.id}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

class Order(models.Model):
    user = models.ForeignKey('Akk', on_delete=models.SET_NULL, null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    total_price = models.IntegerField()
    status = models.CharField(max_length=20, default='pending')  # pending, paid, shipped, delivered

    def __str__(self):
        return f"Order #{self.id}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.IntegerField()  # цена на момент заказа

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"