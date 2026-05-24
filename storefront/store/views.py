from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse, HttpResponse
from django.views.generic import ListView, DetailView, TemplateView
from django.views.decorators.http import require_POST
from django.conf import settings

from .models import Product, Collection, Cart, CartItem, Order, OrderItem, Customer, Address


def get_wishlist_ids(request):
    return request.session.setdefault('wishlist', [])


def home(request):
    featured_products = Product.objects.filter(
        collection__featured_product__isnull=False
    ).select_related('collection')[:8]
    
    if not featured_products:
        featured_products = Product.objects.select_related('collection')[:8]
    
    collections = Collection.objects.prefetch_related('product_set').all()[:8]
    trending = Product.objects.select_related('collection').order_by('-created_at')[:8]
    
    context = {
        'featured_products': featured_products,
        'collections': collections,
        'trending': trending,
    }
    return render(request, 'store/home.html', context)


class ProductListView(ListView):
    model = Product
    template_name = 'store/product_list.html'
    context_object_name = 'products'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Product.objects.select_related('collection').prefetch_related('promotions')
        
        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(Q(title__icontains=q) | Q(description__icontains=q))
        
        collection = self.request.GET.get('collection')
        if collection:
            queryset = queryset.filter(collection_id=collection)
        
        price = self.request.GET.get('price')
        if price:
            if price == '0-50':
                queryset = queryset.filter(unit_price__lt=50)
            elif price == '50-100':
                queryset = queryset.filter(unit_price__gte=50, unit_price__lte=100)
            elif price == '100-500':
                queryset = queryset.filter(unit_price__gte=100, unit_price__lte=500)
            elif price == '500+':
                queryset = queryset.filter(unit_price__gt=500)
        
        sort = self.request.GET.get('sort')
        if sort == 'price_asc':
            queryset = queryset.order_by('unit_price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-unit_price')
        elif sort == 'newest':
            queryset = queryset.order_by('-created_at')
        elif sort == 'name':
            queryset = queryset.order_by('title')
        else:
            queryset = queryset.order_by('-created_at')
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['collections'] = Collection.objects.all()
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'store/product_detail.html'
    context_object_name = 'product'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_products'] = Product.objects.filter(
            collection=self.object.collection
        ).exclude(id=self.object.id)[:4]
        context['is_in_wishlist'] = self.object.id in get_wishlist_ids(self.request)
        return context


def collections_view(request):
    collections = Collection.objects.prefetch_related('product_set').all()
    return render(request, 'store/collections.html', {'collections': collections})


def wishlist_view(request):
    wishlist_ids = get_wishlist_ids(request)
    products = Product.objects.filter(id__in=wishlist_ids).select_related('collection')
    products = sorted(products, key=lambda product: wishlist_ids.index(product.id)) if wishlist_ids else []
    return render(request, 'store/wishlist.html', {'products': products})


@require_POST
def toggle_wishlist(request, product_id):
    get_object_or_404(Product, id=product_id)
    wishlist_ids = get_wishlist_ids(request)

    if product_id in wishlist_ids:
        wishlist_ids.remove(product_id)
        messages.success(request, 'Removed from wishlist')
    else:
        wishlist_ids.append(product_id)
        messages.success(request, 'Added to wishlist')

    request.session['wishlist'] = wishlist_ids
    request.session.modified = True

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'wishlist'
    return redirect(next_url)


def get_or_create_cart(request):
    if not request.session.session_key:
        request.session.create()
    
    cart_id = request.session.get('cart_id')
    if cart_id:
        try:
            cart = Cart.objects.get(id=cart_id)
        except Cart.DoesNotExist:
            cart = Cart.objects.create()
            request.session['cart_id'] = cart.id
    else:
        cart = Cart.objects.create()
        request.session['cart_id'] = cart.id
    
    return cart


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    quantity = max(1, min(quantity, product.inventory))
    
    cart = get_or_create_cart(request)
    
    try:
        cart_item = CartItem.objects.get(cart=cart, product=product)
        cart_item.quantity += quantity
        cart_item.quantity = min(cart_item.quantity, product.inventory)
        cart_item.save()
    except CartItem.DoesNotExist:
        cart_item = CartItem.objects.create(
            cart=cart,
            product=product,
            quantity=quantity,
            unit_price=product.unit_price
        )
    
    cart_items = CartItem.objects.filter(cart=cart)
    cart_count = sum(item.quantity for item in cart_items)
    
    if request.headers.get('HX-Request'):
        response = HttpResponse(str(cart_count))
        response['HX-Trigger'] = 'cart-updated'
        return response
    
    return JsonResponse({'status': 'success', 'cart_count': cart_count})


@require_POST
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    
    cart = cart_item.cart
    cart_items = CartItem.objects.filter(cart=cart)
    cart_count = sum(item.quantity for item in cart_items)
    cart_total = sum(item.quantity * (item.unit_price or item.product.unit_price) for item in cart_items)
    
    if request.headers.get('HX-Request'):
        response = render(request, 'store/partials/cart_section.html', {
            'cart': cart,
            'cart_items': cart_items,
            'cart_total': cart_total,
            'cart_count': cart_count,
        })
        response['HX-Trigger'] = 'cart-updated'
        return response
    
    return JsonResponse({'status': 'success', 'cart_count': cart_count, 'cart_total': cart_total})


@require_POST
def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    quantity = int(request.POST.get('quantity', 1))
    quantity = min(quantity, cart_item.product.inventory)
    
    if quantity <= 0:
        cart_item.delete()
    else:
        cart_item.quantity = quantity
        cart_item.save()
    
    cart = cart_item.cart
    cart_items = CartItem.objects.filter(cart=cart)
    cart_count = sum(item.quantity for item in cart_items)
    cart_total = sum(item.quantity * (item.unit_price or item.product.unit_price) for item in cart_items)
    
    if request.headers.get('HX-Request'):
        response = render(request, 'store/partials/cart_section.html', {
            'cart': cart,
            'cart_items': cart_items,
            'cart_total': cart_total,
            'cart_count': cart_count,
        })
        response['HX-Trigger'] = 'cart-updated'
        return response
    
    return JsonResponse({'status': 'success', 'cart_count': cart_count, 'cart_total': cart_total})


def cart_view(request):
    cart = get_or_create_cart(request) if request.session.get('cart_id') else None
    if cart:
        cart_items = CartItem.objects.filter(cart=cart).select_related('product')
        cart_total = sum(item.quantity * (item.unit_price or item.product.unit_price) for item in cart_items)
    else:
        cart_items = []
        cart_total = 0
    
    return render(request, 'store/cart.html', {
        'cart': cart,
        'cart_items': cart_items,
        'cart_total': cart_total,
    })


def cart_count(request):
    cart_id = request.session.get('cart_id')
    if cart_id:
        try:
            cart = Cart.objects.get(id=cart_id)
            from django.db.models import Sum
            cart_count = cart.cartitem_set.aggregate(total=Sum('quantity'))['total'] or 0
            return HttpResponse(str(cart_count))
        except Cart.DoesNotExist:
            pass
    return HttpResponse('0')


@login_required
def checkout(request):
    cart = get_or_create_cart(request) if request.session.get('cart_id') else None
    customer = Customer.objects.filter(email=request.user.email).first() if request.user.email else None
    address = Address.objects.filter(customer=customer).first() if customer else None

    if cart:
        cart_items = CartItem.objects.filter(cart=cart).select_related('product')
        cart_total = sum(item.quantity * (item.unit_price or item.product.unit_price) for item in cart_items)
    else:
        cart_items = []
        cart_total = 0
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty')
        return redirect('cart')
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = (request.user.email or request.POST.get('email', '')).strip()
        phone = request.POST.get('phone', '').strip()
        address_line = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        state = request.POST.get('state', '').strip()
        zip_code = request.POST.get('zip_code', '').strip()

        if not request.user.email and email:
            request.user.email = email

        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.save(update_fields=['first_name', 'last_name', 'email'])

        customer, created = Customer.objects.update_or_create(
            email=email,
            defaults={
                'first_name': first_name or request.user.username,
                'last_name': last_name or '-',
                'phone': phone or '-',
            }
        )
        
        Address.objects.update_or_create(
            customer=customer,
            defaults={
                'street': address_line,
                'city': city,
                'state': state,
                'zip_code': zip_code,
            }
        )
        
        order = Order.objects.create(
            customer=customer,
            payment_status='P',
        )
        
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                unit_price=item.unit_price or item.product.unit_price,
            )
        
        cart_items.delete()
        
        messages.success(request, f'Order #{order.uid} placed successfully!')
        return redirect('order_confirmation', order_id=order.uid)
    
    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'customer': customer,
        'address': address,
    })


def order_confirmation(request, order_id):
    order = get_object_or_404(Order, uid=order_id)
    order_items = OrderItem.objects.filter(order=order).select_related('product')
    
    return render(request, 'store/order_confirmation.html', {
        'order': order,
        'order_items': order_items,
    })


@login_required
def order_history(request):
    orders = Order.objects.filter(customer__email=request.user.email).prefetch_related(
        'orderitem_set__product'
    ).order_by('-placed_at') if request.user.email else []
    
    return render(request, 'store/order_history.html', {'orders': orders})


from django.contrib.auth import authenticate, login, logout


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Welcome back!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'store/auth/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        if password != password2:
            messages.error(request, 'Passwords do not match')
            return render(request, 'store/auth/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'store/auth/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'store/auth/register.html')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        messages.success(request, 'Account created successfully!')
        return redirect('home')
    
    return render(request, 'store/auth/register.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out')
    return redirect('home')


@login_required
def profile_view(request):
    try:
        customer = Customer.objects.get(email=request.user.email)
    except Customer.DoesNotExist:
        customer = None

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        phone = request.POST.get('phone', '').strip()

        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.save(update_fields=['first_name', 'last_name'])

        customer, _ = Customer.objects.update_or_create(
            email=request.user.email,
            defaults={
                'first_name': first_name or request.user.username,
                'last_name': last_name or '-',
                'phone': phone or '-',
            }
        )

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    return render(request, 'store/profile.html', {'customer': customer})
