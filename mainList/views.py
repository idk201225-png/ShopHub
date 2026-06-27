from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import *
from django.contrib import messages 
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from django_ratelimit.decorators import ratelimit


# Create your views here.
@ratelimit(key='ip', rate='5/m', block=True)
def main(request):
    data = {
        'title': 'Главная страница',
        'values': ['Python', 'Django', 'PostgreSQL']
    }
    if request.method == 'POST':
        Email = request.POST.get('Email')

        Add.objects.create(email=Email)
    
        return redirect('main')
    return render(request, "main/main.html")

@ratelimit(key='ip', rate='5/m', block=True, method='POST')
def Reg(request):
    if request.method == 'POST':
        uname = request.POST.get('uname')
        email = request.POST.get('Email')
        password = request.POST.get('password')

        if Akk.objects.filter(email=email).exists():
            messages.error(request, 'Пользователь с таким email уже существует')
            return redirect('Reg')
        
        user = Akk.objects.create(name=uname, password=password, email=email)
        request.session['user_id'] = user.id
        request.session['user_name'] = user.name
        return redirect('account')
    return render(request, "Reg/Reg.html")

@ratelimit(key='ip', rate='5/m', block=True, method='POST')
def Log(request):
    if request.method == 'POST':
        email = request.POST.get('Email')
        password = request.POST.get('password')
        try:
            user = Akk.objects.get(email=email, password=password)
            request.session['user_id'] = user.id
            request.session['user_name'] = user.name
            return redirect('account')
        except Akk.DoesNotExist:
            messages.error(request, 'Неверный email или пароль')
            return redirect('Log')
    return render(request, "Log/Log.html")

@ratelimit(key='ip', rate='5/m', block=True)
def stock(request):
    if request.method == 'POST':
        Email = request.POST.get('Email')

        Add.objects.create(email=Email)
    
        return redirect('stock')
    return render(request, "stock/stock.html")

@ratelimit(key='ip', rate='5/m', block=True)
def contacts(request):
    if request.method == 'POST':
        Email = request.POST.get('Email', '').strip()
        name = request.POST.get('name', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        if not name:
            Add.objects.create(email=Email)
        else:
            Cont.objects.create(email=Email, message=message, subject=subject, name=name)
        

        return redirect('contacts')
    return render(request, "contacts/contacts.html")

def catalog(request):
    """Универсальный каталог товаров"""
    products = Product.objects.all()
    categories = Category.objects.all()
    
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    try:
        min_price = int(request.GET.get('min_price', 0))
        max_price = int(request.GET.get('max_price', 100000))
    except ValueError:
        min_price = 0
        max_price = 100000
    
    products = products.filter(price__gte=min_price, price__lte=max_price)
    
    in_stock_only = request.GET.get('in_stock') == 'on'
    if in_stock_only:
        products = products.filter(in_stock=True)
    
    sort_by = request.GET.get('sort', 'default')
    sort_mapping = {
        'price_asc': 'price',
        'price_desc': '-price',
        'name_asc': 'name',
        'name_desc': '-name',
        'newest': '-created_at',
    }
    if sort_by in sort_mapping:
        products = products.order_by(sort_mapping[sort_by])
    else:
        products = products.order_by('-created_at')
    
    paginator = Paginator(products, 8)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'products': page_obj,
        'categories': categories,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
        'in_stock_only': in_stock_only,
        'sort_by': sort_by,
        'selected_category': category_slug,
    }
    
    return render(request, 'catalog/catalog.html', context)


def category_products(request, slug):
    """Отображение товаров конкретной категории"""
    return catalog(request)

def api_categories(request):
    """API для получения категорий"""
    categories = Category.objects.all()
    data = [
        {
            'id': cat.id,
            'name': cat.name,
            'slug': cat.slug,
        }
        for cat in categories
    ]
    return JsonResponse(data, safe=False)

def api_products(request):
    products = Product.objects.all()
    
    sale_only = request.GET.get('sale') == 'true'
    if sale_only:
        products = products.filter(is_on_sale=True)
    
    data = [
        {
            'id': p.id,
            'name': p.name,
            'slug': p.slug,
            'category_slug': p.category.slug,
            'category_name': p.category.name,
            'price': p.price,
            'sale_price': p.sale_price,
            'discount_percent': p.discount_percent,
            'is_on_sale': p.is_on_sale,
            'is_bestseller': p.is_bestseller,
            'description': p.description,
            'in_stock': p.in_stock,
            'image': p.get_display_image(),
        }
        for p in products
    ]
    return JsonResponse(data, safe=False)

@csrf_exempt
@require_http_methods(["POST"])
@ratelimit(key='ip', rate='5/m', block=True)
def api_subscribe(request):
    """API для подписки на новости"""
    try:
        data = json.loads(request.body)
        email = data.get('email')

        return JsonResponse({'status': 'success', 'message': 'Подписка оформлена'})
    except:
        return JsonResponse({'status': 'error', 'message': 'Ошибка'}, status=400)

def delivery(request):
    return render(request, "about_us/delivery.html") 

@ratelimit(key='ip', rate='5/m', block=True)
def about_us(request):
    if request.method == 'POST':
        Email = request.POST.get('Email')

        Add.objects.create(email=Email)

        return redirect('about_us')
    return render(request, "about_us/about_us.html")

@ratelimit(key='ip', rate='5/m', block=True)
def hl(request):
    if request.method == 'POST':
        Uname = request.POST.get('uname')
        Email = request.POST.get('Email')
        Problem = request.POST.get('problem')
        Reason_hl = request.POST.get('reason_hl')

        Help.objects.create(name=Uname, email=Email, problem=Problem, reason_hl=Reason_hl)

        return redirect('help')
    return render(request, "about_us/help.html")

@ratelimit(key='ip', rate='5/m', block=True)
def ret(request):
    if request.method == 'POST':
        Uname = request.POST.get('uname')
        Email = request.POST.get('Email')
        Num = request.POST.get('Numreturn')
        Problem = request.POST.get('problem_return')
        Reason = request.POST.get('reason')

        Ret.objects.create(name=Uname, email=Email, problem=Problem, num=Num, reason=Reason)

        return redirect('return')
    return render(request, "about_us/return.html")

def account(request):
    if not request.session.get('user_id'):
        messages.error(request, 'Пожалуйста, войдите в аккаунт')
        return redirect('Log')
    
    user = Akk.objects.get(id=request.session['user_id'])
    context = {
        'user': user,
    }
    return render(request, "Akk/Akk.html", context)

def logout(request):
    request.session.flush()
    messages.success(request, 'Вы вышли из аккаунта')
    return redirect('main')

def basket(request):
    return render(request, "basket/basket.html")

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.shortcuts import get_object_or_404
import json

# Вспомогательная функция для получения/создания корзины
def get_cart(request):
    cart = None
    if request.session.get('user_id'):
        user = Akk.objects.get(id=request.session['user_id'])
        cart, created = Cart.objects.get_or_create(user=user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key, user__isnull=True)
    return cart

@csrf_exempt
@require_http_methods(["GET"])
def api_cart(request):
    cart = get_cart(request)
    items = []
    total = 0
    for item in cart.items.select_related('product').all():
        price = item.product.sale_price if item.product.is_on_sale and item.product.sale_price else item.product.price
        items.append({
            'id': item.product.id,
            'name': item.product.name,
            'price': price,
            'quantity': item.quantity,
            'image': item.product.get_display_image(),
            'in_stock': item.product.in_stock,
        })
        total += price * item.quantity
    return JsonResponse({'items': items, 'total': total, 'count': sum(item['quantity'] for item in items)})

@csrf_exempt
@require_http_methods(["POST"])
def api_cart_add(request):
    data = json.loads(request.body)
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 1))
    if not product_id:
        return JsonResponse({'error': 'product_id required'}, status=400)
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    return JsonResponse({'status': 'ok'})

@csrf_exempt
@require_http_methods(["POST"])
def api_cart_update(request):
    data = json.loads(request.body)
    product_id = data.get('product_id')
    quantity = int(data.get('quantity'))
    if quantity < 0:
        return JsonResponse({'error': 'quantity must be >= 0'}, status=400)
    cart = get_cart(request)
    cart_item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
    if quantity == 0:
        cart_item.delete()
    else:
        cart_item.quantity = quantity
        cart_item.save()
    return JsonResponse({'status': 'ok'})

@csrf_exempt
@require_http_methods(["POST"])
def api_cart_remove(request):
    data = json.loads(request.body)
    product_id = data.get('product_id')
    cart = get_cart(request)
    cart_item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
    cart_item.delete()
    return JsonResponse({'status': 'ok'})

@csrf_exempt
@require_http_methods(["POST"])
def api_cart_clear(request):
    cart = get_cart(request)
    cart.items.all().delete()
    return JsonResponse({'status': 'ok'})

@csrf_exempt
@require_http_methods(["POST"])
def api_checkout(request):
    cart = get_cart(request)
    if not cart.items.exists():
        return JsonResponse({'error': 'Cart is empty'}, status=400)
    total = 0
    # Создаём заказ
    user = None
    if request.session.get('user_id'):
        user = Akk.objects.get(id=request.session['user_id'])
    order = Order.objects.create(
        user=user,
        session_key=request.session.session_key,
        total_price=0,
        status='pending'
    )
    for item in cart.items.select_related('product').all():
        price = item.product.sale_price if item.product.is_on_sale and item.product.sale_price else item.product.price
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=price
        )
        total += price * item.quantity
    order.total_price = total
    order.save()
    # Очищаем корзину
    cart.items.all().delete()
    return JsonResponse({'status': 'ok', 'order_id': order.id, 'total': total})

# Внедрите Rate Limiting на эндпоинты входа и регистрации (для Flask – flask-limiter, для Django – django-ratelimit или напишите простой декоратор с использованием кэша).
# Добавьте валидацию длины и формата email при регистрации (если ещё не сделано).