from django.contrib import admin
from .models import Listing, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'id']
    search_fields = ['name']

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'category', 'seller', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['title', 'description']