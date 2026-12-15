# challenges/admin.py

from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'max_allowed_price', 'stock_quantity',
                    'reorder_level', 'is_promotional', 'status', 'warehouse_country')
    list_filter = ('category', 'status', 'is_promotional')
    search_fields = ('name',)
