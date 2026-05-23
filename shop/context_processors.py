from .models import Cart
from .models import Category

def cart_count(request):
    cart_count = 0
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_count = cart.total_items
        test = None
    return {'cart_count': cart_count}

def categories_context(request):
    """Add categories to the context."""
    categories = Category.objects.all()
    return {'categories': categories}