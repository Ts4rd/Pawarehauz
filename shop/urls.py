from django.urls import path
from . import views

urlpatterns = [
    # Home Page
    path('', views.home, name='home'),
    path('about/', views.about_view, name='about_us'),

    path('products/', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('buy-now/<int:pk>/', views.buy_now, name='buy_now'),
    path('cart/', views.cart_view, name='cart'),
    path('delete-cart-item/<int:item_id>/', views.delete_cart_item, name='delete_cart_item'),
    path('delete-selected-items/', views.delete_selected_items, name='delete_selected_items'),
    path('update-cart-quantity/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('deals/', views.deals_view, name='deals'),

    # Checkout URLs
    path('checkout/', views.checkout_view, name='checkout'),
    path('order-success/', views.order_success, name='order_success'),
    path('apply-voucher/', views.apply_voucher, name='apply_voucher'),
    path('apply-coins/', views.apply_coins, name='apply_coins'),
    path('place-order/', views.place_order, name='place_order'),
    path('delete-order/<int:order_id>/', views.delete_order, name='delete_order'),
    
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),

    # Authentication URLs
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot/', views.forgot_password, name='forgot'),
    path('reset-password/<str:token>/', views.reset_password, name='reset_password'),
    path('view_demo_email/', views.view_demo_email, name='view_demo_email'),
    path('change-password/', views.change_password, name='change_password'),

    # User-related URLs (Profile, Wishlist, Purchases)
    path('profile/', views.profile, name='profile'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('toggle-wishlist/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    path('purchases/', views.purchases_view, name='purchases'),
    
    # Address management URLs
    path('addresses/', views.addresses_view, name='addresses'),
    path('addresses/add/', views.add_address, name='add_address'),
    path('addresses/edit/<int:address_id>/', views.edit_address, name='edit_address'),
    path('addresses/delete/<int:address_id>/', views.delete_address, name='delete_address'),
    path('addresses/set-default/<int:address_id>/', views.set_default_address, name='set_default_address'),

    # other paths
    path('subscribe/', views.subscribe_view, name='subscribe'),
    path('contact/', views.contact_view, name='contact'),
    path('login/facebook/', views.facebook_direct, name='facebook_login'),
    path('login/google/', views.google_login, name='google_login'),
    path('careers/', views.careers, name='careers'),
]
