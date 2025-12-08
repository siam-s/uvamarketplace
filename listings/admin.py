from django.contrib import admin
from .models import Listing, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'id']
    search_fields = ['name']
    
    def has_delete_permission(self, request, obj=None):
        # Allow superusers to delete categories
        return request.user.is_superuser

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'category', 'seller', 'created_at']
    list_filter = ['category', 'created_at', 'seller']
    search_fields = ['title', 'description', 'seller__username']
    actions = ['delete_selected']
    
    def has_delete_permission(self, request, obj=None):
        # Allow superusers to delete any listing
        return request.user.is_superuser
    
    def get_actions(self, request):
        actions = super().get_actions(request)
        # Ensure delete action is always available for superusers
        if request.user.is_superuser and 'delete_selected' not in actions:
            actions['delete_selected'] = (
                admin.actions.delete_selected,
                'delete_selected',
                admin.actions.delete_selected.short_description
            )
        return actions