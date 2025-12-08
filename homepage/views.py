from django.shortcuts import render, redirect
from django.http import HttpResponse
from listings.models import Listing, Category
import json  # Add this import


def index(request):
    if (request.user.is_authenticated):
        return redirect('marketplace_dashboard')
    return render(request, 'public.html')

def marketplace_dashboard(request):
    all_listings = Listing.objects.all().order_by('-created_at') 
    search_query = request.GET.get('q', '').strip()
    min_price = request.GET.get('min', '').strip()
    max_price = request.GET.get('max', '').strip()
    # Allow multiple categories to be selected; getlist returns a list of values
    selected_categories = request.GET.getlist('category')

    # Only filter if search query has actual content
    if search_query:
        all_listings = all_listings.filter(title__icontains=search_query)

    # Filter by category (support multiple selection)
    if selected_categories:
        # filter out empty values and convert to ints
        try:
            category_ids = [int(c) for c in selected_categories if str(c).strip() != '']
            if category_ids:
                all_listings = all_listings.filter(categories__id__in=category_ids)
        except (ValueError, TypeError):
            pass
    
    # Only filter if min price is provided and not empty
    if min_price:
        try:
            all_listings = all_listings.filter(price__gte=float(min_price))
        except (ValueError, TypeError):
            pass  # Invalid number, skip filter
    
    # Only filter if max price is provided and not empty
    if max_price:
        try:
            all_listings = all_listings.filter(price__lte=float(max_price))
        except (ValueError, TypeError):
            pass  # Invalid number, skip filter

    # Parse custom categories for each listing
    for listing in all_listings:
        if listing.custom_categories:
            try:
                listing.custom_category_list = json.loads(listing.custom_categories)
            except (json.JSONDecodeError, TypeError):
                listing.custom_category_list = []
        else:
            listing.custom_category_list = []

    # Get all categories for the dropdown
    categories = Category.objects.all().order_by('name')
    
    context = {
        'listings': all_listings,
        'search_query': search_query,
        'min': min_price,
        'max': max_price,
        'selected_categories': selected_categories,  # Fixed typo: was 'selected_category'
        'categories': categories,
    }
    
    return render(request, 'dashboard.html', context)