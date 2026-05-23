from django.contrib import admin
from .models import Product, Order, OrderItem, Category, Cart, CartItem

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'price', 'stock', 'category')
    list_filter = ('category',)
    search_fields = ('title', 'description')
    list_editable = ('price', 'stock')
    ordering = ('-id',)
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'category')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'stock')
        }),
        ('Media', {
            'fields': ('image',)
        }),
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'ordered_date', 'is_ordered', 'total_price')
    list_filter = ('is_ordered',)
    search_fields = ('user__username',)
    ordering = ('-ordered_date',)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity')
    search_fields = ('product__title', 'order__user__username')
    autocomplete_fields = ('product', 'order')


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'updated_at', 'total_price', 'total_items')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'product', 'quantity', 'total_price')
    list_filter = ('added_at',)
    search_fields = ('product__title', 'cart__user__username')
    autocomplete_fields = ('product', 'cart')
