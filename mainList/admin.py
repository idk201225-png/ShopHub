from django.contrib import admin
from .models import *
from django.utils.html import format_html
# Register your models here.
admin.site.register(Akk)
admin.site.register(Add)
admin.site.register(Help)
admin.site.register(Ret)
admin.site.register(Cont)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'order', 'product_count']
    list_editable = ['order']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Товаров'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['thumbnail_preview', 'name', 'category', 'price', 'in_stock', 'is_new', 'is_bestseller', 'created_at', 'is_on_sale', 'sale_price']
    list_filter = ['category', 'in_stock', 'is_new', 'is_bestseller', 'created_at']
    list_editable = ['price', 'in_stock', 'is_new', 'is_bestseller']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_per_page = 25
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'category', 'description')
        }),
        ('Цена и наличие', {
            'fields': ('price', 'in_stock', 'is_on_sale', 'sale_price')
        }),
        ('Маркировка', {
            'fields': ('is_new', 'is_bestseller'),
            'classes': ('wide',)
        }),
        ('Изображения', {
            'fields': ('image', 'image_url'),
            'description': 'Загрузите изображение или укажите ссылку на картинку'
        }),
    )
    
    def thumbnail_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit:cover; border-radius:8px;" />', obj.image.url)
        return format_html('<span style="color:gray;">Нет фото</span>')
    thumbnail_preview.short_description = 'Фото'

from .models import Cart, CartItem, Order, OrderItem

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'session_key', 'created_at', 'updated_at']
    list_filter = ['created_at']

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'cart', 'product', 'quantity']
    list_filter = ['cart']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at']

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'product', 'quantity', 'price']