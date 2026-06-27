from django.urls import path
from . import views
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
        path('', views.main, name='main'),
        path('reg/', views.Reg, name='Reg'),
        path('log/', views.Log, name='Log'),
        path('stock/', views.stock, name='stock'),
        path('contacts/', views.contacts, name='contacts'),
        path('catalog/', views.catalog, name='catalog'),
        path('about_us', views.about_us, name='about_us'),
        path('delivery/', views.delivery, name='delivery'),
        path('help/', views.hl, name='help'),
        path('return/', views.ret, name='return'),
        path('account/', views.account, name='account'),
        path('logout/', views.logout, name='logout'),
        path('catalog/', views.catalog, name='catalog'),
        path('basket/', views.basket, name='basket'),
        path('catalog/category/<slug:slug>/', views.category_products, name='category_products'),
        path('api/categories/', views.api_categories, name='api_categories'),
        path('api/products/', views.api_products, name='api_products'),
        path('api/subscribe/', views.api_subscribe, name='api_subscribe'),
        path('api/cart/', views.api_cart, name='api_cart'),
        path('api/cart/add/', views.api_cart_add, name='api_cart_add'),
        path('api/cart/update/', views.api_cart_update, name='api_cart_update'),
        path('api/cart/remove/', views.api_cart_remove, name='api_cart_remove'),
        path('api/cart/clear/', views.api_cart_clear, name='api_cart_clear'),
        path('api/checkout/', views.api_checkout, name='api_checkout'),
    ]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)