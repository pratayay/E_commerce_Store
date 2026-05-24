def cart(request):
    from store.models import Cart, CartItem
    
    cart_count = 0
    cart_total = 0
    
    if request.session.session_key is None:
        request.session.create()
    
    try:
        cart_obj = Cart.objects.get(id=request.session.get('cart_id'))
        cart_items = CartItem.objects.filter(cart=cart_obj).select_related('product')
        cart_count = sum(item.quantity for item in cart_items)
        cart_total = sum(item.quantity * (item.unit_price or item.product.unit_price) for item in cart_items)
    except (Cart.DoesNotExist, KeyError):
        cart_obj = None
        cart_items = []
    
    return {
        'cart_count': cart_count,
        'cart_total': cart_total,
        'cart': cart_obj,
    }
