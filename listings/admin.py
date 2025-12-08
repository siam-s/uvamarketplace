from django.contrib import admin
from .models import Listing, Category, ListingMedia

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'id']
    search_fields = ['name']
    
    def has_delete_permission(self, request, obj=None):
        # Allow superusers to delete categories
        return request.user.is_superuser

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'seller', 'created_at']  # Removed 'category'
    list_filter = ['created_at', 'seller']  # Removed 'category'
    search_fields = ['title', 'description', 'seller__username']
    filter_horizontal = ['categories']  # Add this for managing many-to-many relationship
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

# Register ListingMedia if needed
@admin.register(ListingMedia)
class ListingMediaAdmin(admin.ModelAdmin):
    list_display = ['listing', 'is_video']
    list_filter = ['is_video']