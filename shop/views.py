from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, get_object_or_404
from .models import *
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils.crypto import get_random_string
from django.utils.timezone import now, timedelta
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
import json
from django.views.decorators.http import require_POST
from datetime import datetime
from django.http import HttpRequest



def home(request):
    """Home page view."""
    return render(request, 'shop/home.html')

def about_view(request):
    return render(request, 'shop/about_us.html')

def login_page(request):
    """User login page view."""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)
        if user:
            login(request, user)  # Create session
            messages.success(request, 'Successfully logged in')
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials')

    return render(request, 'shop/authentication/login.html')

def register_page(request):
    """User registration page view."""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        email = request.POST.get('email')

        if User.objects.filter(username=username, email=email, password=password).exists():
            messages.error(request, 'account already exists')
            
        elif password != confirm_password:
            messages.error(request, 'Passwords do not match')
        else:
            user = User.objects.create_user(username=username, password=password, email=email)
            login(request, user)  # Auto-login after registration
            messages.success(request, 'Account created successfully')

            return redirect('login')

            return redirect('home')


    return render(request, 'shop/authentication/register.html')

def logout_view(request):
    """Logout view."""

        # Clear any existing messages
    list(messages.get_messages(request))

    logout(request)
    messages.success(request, 'Successfully logged out')
    return redirect('login')

def forgot_password(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        try:
            user = User.objects.get(username=username)

            # Generate token
            token = get_random_string(48)
            expires_at = now() + timedelta(hours=1)

            # Create PasswordReset entry
            PasswordReset.objects.create(user=user, token=token, expires_at=expires_at)

            reset_link = request.build_absolute_uri(
                reverse('reset_password', kwargs={'token': token})
            )

            # Store for demo or email sending
            request.session['demo_emails'] = [{
                'sender': 'support@pawarehauz.com',
                'sender_email': 'support@pawarehauz.com',
                'username': user.username,
                'subject': 'Reset Your Password',
                'body_preview': 'Click the button below to reset your password.',
                'reset_link': reset_link,
                'date': now().strftime('%b %d'),
            }]
            return redirect('view_demo_email')

        except User.DoesNotExist:
            messages.error(request, 'Username not found')

    return render(request, 'shop/authentication/forgot.html')

def reset_password(request, token):
    reset_request = get_object_or_404(PasswordReset, token=token)

    if reset_request.expires_at < now():
        messages.error(request, 'Invalid or expired reset link.')
        return redirect('forgot')  # This should match the name in urls.py

    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'authentication/reset_password.html', {'token': token})

        user = reset_request.user  # Assuming ForeignKey to User in PasswordReset model
        user.password = make_password(new_password)
        user.save()
        reset_request.delete()

        messages.success(request, 'Your password has been reset successfully.')
        return redirect('login')  # This should match your login URL name

    return render(request, 'shop/authentication/reset_password.html', {'token': token})


def change_password(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        user = request.user

        # Update username and email
        user.username = username
        user.email = email

        # Handle password change if both fields are filled
        if password or confirm_password:
            if password == confirm_password:
                user.set_password(password)
                messages.success(request, 'Password updated successfully.')
            else:
                return redirect('change_password')

        user.save()
        messages.success(request, 'Account details updated successfully.')

        # If password changed, relogin the user
        return redirect('login')
    return render(request, 'shop/profile/change_password.html')   


def view_demo_email(request):
    demo_emails = request.session.get('demo_emails', [])
    return render(request, 'shop/authentication/gmail_clone.html', {'emails': demo_emails})


@login_required(login_url='login')  # Redirect unauthenticated users to login page
def profile_view(request):
    """User profile page view."""
    if not request.user.is_authenticated:
        raise PermissionDenied
    return render(request, 'shop/profile/my_account.html', {'user': request.user})

@login_required(login_url='login')
def wishlist_view(request):
    """User's wishlist view."""
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'shop/profile/wishlist.html', {'wishlist_items': wishlist_items})

@login_required(login_url='login')
def toggle_wishlist(request, product_id):
    """Toggle product in user's wishlist."""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )
        
        if not created:
            wishlist_item.delete()
            return JsonResponse({'status': 'removed'})
        return JsonResponse({'status': 'added'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required(login_url='login')  # Redirect unauthenticated users to login page
def purchases_view(request):
    """User's purchase history view."""
    if not request.user.is_authenticated:
        raise PermissionDenied
    
    # Fetch user's orders with their items
    orders = Order.objects.filter(user=request.user, is_ordered=True).prefetch_related(
        'items__product'
    ).order_by('-ordered_date')
    
    return render(request, 'shop/profile/purchases.html', {'orders': orders})

def privacy_policy(request):
    return render(request, 'shop/privacy_policy.html')

    
def product_list(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    
    # Get filter parameters
    category_id = request.GET.get('category')
    search_query = request.GET.get('search')
    sort_by = request.GET.get('sort', 'newest')
    
    # Apply filters
    if category_id:
        products = products.filter(category_id=category_id)
    
    if search_query:
        products = products.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Apply sorting
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    else:  # newest
        products = products.order_by('-id')
    
    # Pagination
    paginator = Paginator(products, 51)  # Show 12 products per page
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    context = {
        'products': products,
        'categories': categories,
        'selected_category': int(category_id) if category_id else None,
    }
    return render(request, 'shop/products.html', context)

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart_count = 0
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_count = cart.total_items
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'cart_count': cart_count
    })

@login_required(login_url='login') 
def add_to_cart(request, pk):
    """Add a product to the shopping cart."""
    product = get_object_or_404(Product, pk=pk)
    quantity = int(request.POST.get('quantity', 1))
    
    # Get or create cart for the user
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Get or create cart item
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    # Check if it's an AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': f'{product.title} added to cart!',
            'cart_count': cart.total_items
        })
    
    messages.success(request, f'{product.title} added to cart!')
    return redirect('cart')

@login_required(login_url='login')
def cart_view(request):
    """Shopping cart view."""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.all()
    
    subtotal = cart.total_price
    shipping = 50  # Example shipping cost
    total = subtotal + shipping

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total
    })

@login_required(login_url='login')
def delete_cart_item(request, item_id):
    """Delete an item from the cart."""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_title = cart_item.product.title
    cart_item.delete()
    
    # Get updated cart count
    cart = Cart.objects.get(user=request.user)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': f'{product_title} removed from cart!',
            'cart_count': cart.total_items
        })
    
    messages.success(request, f'{product_title} removed from cart!')
    return redirect('cart')

@login_required(login_url='login')
def update_cart_quantity(request, item_id):
    """Update the quantity of a cart item."""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            new_quantity = int(data.get('quantity', 1))
            
            if new_quantity < 1:
                return JsonResponse({'status': 'error', 'message': 'Quantity must be at least 1'}, status=400)
            
            cart_item.quantity = new_quantity
            cart_item.save()
            
            # Get updated cart totals
            cart = Cart.objects.get(user=request.user)
            
            return JsonResponse({
                'status': 'success',
                'message': 'Quantity updated successfully',
                'cart_count': cart.total_items,
                'subtotal': cart.total_price,
                'total': cart.total_price + 5  # Adding shipping cost
            })
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid request data'}, status=400)
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

  
def deals_view(request):
    """Special deals and offers page view."""
    # For now, we'll use placeholder data
    # In a real implementation, you would fetch deals from the database
    featured_deals = [
        {
            'product': {
                'id': 1,
                'name': 'Premium Laptop',
                'description': 'High-performance laptop with latest specs',
                'image': {'url': '/static/shop/images/laptop.jpg'},
            },
            'original_price': 1299.99,
            'discounted_price': 999.99,
            'discount_percentage': 23
        },
        # Add more featured deals as needed
    ]

    daily_deals = [
        {
            'product': {
                'id': 2,
                'name': 'Wireless Headphones',
                'image': {'url': '/static/shop/images/headphones.jpg'},
            },
            'discounted_price': 79.99,
            'time_remaining': '12:34:56'
        },
        # Add more daily deals as needed
    ]

    flash_sale = {
        'product': {
            'id': 3,
            'name': 'Smartphone',
            'image': {'url': '/static/shop/images/phone.jpg'},
        },
        'original_price': 899.99,
        'discounted_price': 699.99,
        'hours': '12',
        'minutes': '34',
        'seconds': '56'
    }

    return render(request, 'shop/deals.html', {
        'featured_deals': featured_deals,
        'daily_deals': daily_deals,
        'flash_sale': flash_sale
    })

@require_POST
@login_required
def delete_selected_items(request):
    try:
        data = json.loads(request.body)
        item_ids = data.get('item_ids', [])
        
        # Delete all selected items through the cart relationship
        CartItem.objects.filter(id__in=item_ids, cart__user=request.user).delete()
        
        # Get updated cart count through the cart relationship
        cart_count = CartItem.objects.filter(cart__user=request.user).count()
        
        return JsonResponse({
            'status': 'success',
            'message': f'Successfully deleted {len(item_ids)} item(s) from cart',
            'cart_count': cart_count
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=400)
    

@login_required(login_url='login')
def addresses_view(request):
    """View for managing user addresses."""
    addresses = Address.objects.filter(user=request.user)
    return render(request, 'shop/profile/addresses.html', {
        'addresses': addresses,
        'user': request.user
    })

@login_required(login_url='login')
def add_address(request):
    """Add a new address."""
    if request.method == 'POST':
        # If setting as default, unset other default addresses
        if request.POST.get('is_default'):
            Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
        
        Address.objects.create(
            user=request.user,
            full_name=request.POST.get('full_name'),
            street_address=request.POST.get('street_address'),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            postal_code=request.POST.get('postal_code'),
            country=request.POST.get('country'),
            phone_number=request.POST.get('phone_number'),
            is_default=bool(request.POST.get('is_default'))
        )
        messages.success(request, 'Address added successfully!')
        return redirect('addresses')
    
    return render(request, 'shop/profile/add_address.html')

@login_required(login_url='login')
def edit_address(request, address_id):
    """Edit an existing address."""
    address = get_object_or_404(Address, id=address_id, user=request.user)
    
    if request.method == 'POST':
        # If setting as default, unset other default addresses
        if request.POST.get('is_default'):
            Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
        
        address.full_name = request.POST.get('full_name')
        address.street_address = request.POST.get('street_address')
        address.city = request.POST.get('city')
        address.state = request.POST.get('state')
        address.postal_code = request.POST.get('postal_code')
        address.country = request.POST.get('country')
        address.phone_number = request.POST.get('phone_number')
        address.is_default = bool(request.POST.get('is_default'))
        address.save()
        
        messages.success(request, 'Address updated successfully!')
        return redirect('addresses')
    
    return render(request, 'shop/profile/edit_address.html', {'address': address})

@login_required(login_url='login')
def delete_address(request, address_id):
    """Delete an address."""
    address = get_object_or_404(Address, id=address_id, user=request.user)
    address.delete()
    messages.success(request, 'Address deleted successfully!')
    return redirect('addresses')

@login_required(login_url='login')
def set_default_address(request, address_id):
    """Set an address as default."""
    address = get_object_or_404(Address, id=address_id, user=request.user)
    Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
    address.is_default = True
    address.save()
    messages.success(request, 'Default address updated successfully!')
    return redirect('addresses')

@login_required(login_url='login')
def checkout_view(request):
    """Checkout page view."""
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = CartItem.objects.filter(cart=cart).select_related('product')
    
    # Calculate totals
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    shipping = 50  # Default shipping fee
    total = subtotal + shipping
    
    # Get user's default address if exists
    default_address = Address.objects.filter(user=request.user, is_default=True).first()
    
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'default_address': default_address,
    }
    return render(request, 'shop/checkout.html', context)

@login_required(login_url='login')
def apply_voucher(request):
    pass

@login_required(login_url='login')
def apply_coins(request):
    pass

@login_required(login_url='login')
def place_order(request):
    """Place a new order."""
    if request.method == 'POST':
        try:
            cart = get_object_or_404(Cart, user=request.user)
            cart_items = CartItem.objects.filter(cart=cart).select_related('product')
            
            if not cart_items.exists():
                return JsonResponse({
                    'status': 'error',
                    'message': 'Your cart is empty'
                }, status=400)

            # Get default address
            default_address = Address.objects.filter(user=request.user, is_default=True).first()
            if not default_address:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Please add a shipping address first'
                }, status=400)

            # Get form data
            payment_method = request.POST.get('payment_method')
            remarks = request.POST.get('remarks', '')
            
            # Create order
            order = Order.objects.create(
                user=request.user,
                shipping_address=default_address.street_address,
                payment_method=payment_method,
                remarks=remarks,
                total_price=cart.total_price,
                is_ordered=True
            )
            
            # Create order items and update product stock
            for item in cart_items:
                # Create order item
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity
                )
                
                # Update product stock
                product = item.product
                product.stock -= item.quantity
                product.save()
            
            # Clear cart
            cart_items.delete()
            
            return JsonResponse({
                'status': 'success',
                'message': 'Order placed successfully!',
                'order_id': order.id,
                'redirect_url': reverse('order_success')
            })
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Error placing order: {str(e)}'
            }, status=400)
    
    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=400)

def order_success(request):
    return render(request, 'shop/order_success.html')

@login_required(login_url='login')
def buy_now(request, pk):
    """Handle buy now functionality."""
    if request.method == 'POST':
        try:
            product = get_object_or_404(Product, pk=pk)
            quantity = int(request.POST.get('quantity', 1))
            
            # Check if product is in stock
            if product.stock < quantity:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Not enough stock available'
                }, status=400)
            
            # Get or create cart
            cart, created = Cart.objects.get_or_create(user=request.user)
            
            # Clear existing cart items
            cart.items.all().delete()
            
            # Add the product to cart
            CartItem.objects.create(
                cart=cart,
                product=product,
                quantity=quantity
            )
            
            # Get default address
            default_address = Address.objects.filter(user=request.user, is_default=True).first()
            if not default_address:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Please add a shipping address first',
                    'redirect_url': reverse('add_address')
                }, status=400)
            
            # Redirect to checkout page
            return JsonResponse({
                'status': 'success',
                'message': 'Redirecting to checkout...',
                'redirect_url': reverse('checkout')
            })
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Error processing request: {str(e)}'
            }, status=400)
    
    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=400)

@login_required(login_url='login')
def delete_order(request, order_id):
    """Delete a user's order."""
    if request.method == 'POST':
        try:
            order = get_object_or_404(Order, id=order_id, user=request.user)
            
            # Restore product stock
            for item in order.items.all():
                product = item.product
                product.stock += item.quantity
                product.save()
            
            # Delete the order
            order.delete()
            
            return JsonResponse({
                'status': 'success',
                'message': 'Order deleted successfully'
            })
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Error deleting order: {str(e)}'
            }, status=400)
    
    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=400)
@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    dob_errors = {}

    if request.method == 'POST':
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']

        profile.phone = request.POST.get('phone', profile.phone)
        profile.gender = request.POST.get('gender', profile.gender)

        # Validate DOB fields
        dob_day = request.POST.get('dob_day')
        dob_month = request.POST.get('dob_month')
        dob_year = request.POST.get('dob_year')

        if not dob_day:
            dob_errors['dob_day'] = "Please fill in this field"
        if not dob_month:
            dob_errors['dob_month'] = "Please fill in this field"
        if not dob_year:
            dob_errors['dob_year'] = "Please fill in this field"

        if not dob_errors:
            try:
                dob = datetime.strptime(f"{dob_year}-{dob_month}-{dob_day}", "%Y-%m-%d")
                profile.date_of_birth = dob.date()
            except ValueError:
                messages.error(request, "Invalid date format")

        name = request.POST.get('name', '').strip()
        if name:
            first_name, *last_name = name.split()
            request.user.first_name = first_name
            request.user.last_name = ' '.join(last_name) if last_name else ''
            request.user.save()

        if not dob_errors:
            profile.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')

    days = range(1, 32)
    months = range(1, 13)
    years = range(1900, datetime.now().year + 1)

    context = {
        'days': days,
        'months': months,
        'years': years,
        'dob_errors': dob_errors,
    }

    return render(request, 'shop/profile/my_account.html', context)

def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')

        messages.success(request, 'Message sent successfully!')
        return redirect('contact')  # Or wherever you want to redirect
    return render(request, 'shop/contact.html')

@require_POST
def subscribe_view(request):
    # Logic to store subscriber info (optional)
    return JsonResponse({'message': 'Subscribed successfully'})

def facebook_direct(request: HttpRequest):
    return redirect("https://www.facebook.com/profile.php?id=61576718091701")

def google_login(request: HttpRequest):
    return redirect("https://accounts.google.com/signin")

def careers(request):
    return render(request, 'shop/careers.html')