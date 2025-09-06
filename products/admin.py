from django.contrib import admin
from .models import Category, Product, Transaction, Sale, UserProfile

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'cost_price', 'selling_price', 'stock_quantity', 'is_low_stock']
    list_filter = ['category']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['product', 'transaction_type', 'quantity', 'price_per_unit', 'total_amount', 'date']
    list_filter = ['transaction_type', 'date']
    search_fields = ['product__name']

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['total_amount', 'net_amount', 'payment_method', 'created_at']
    list_filter = ['payment_method', 'created_at']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone']
    list_filter = ['role']
    search_fields = ['user__username', 'user__email']
