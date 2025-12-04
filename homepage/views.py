from django.shortcuts import render, redirect
from django.http import HttpResponse
from listings.models import Listing

def index(request):
    if (request.user.is_authenticated):
        return redirect('marketplace_dashboard')
    return render(request, 'public.html')
def marketplace_dashboard(request):
    all_listings = Listing.objects.all().order_by('-created_at') 
    search_query = request.GET.get('q', None)
    min = request.GET.get('min', None)
    max = request.GET.get('max', None)


    if search_query: all_listings = all_listings.filter(title__icontains=search_query)
    if min: all_listings = all_listings.filter(price__gte=min)
    if max: all_listings = all_listings.filter(price__lte=max)
    
    context = {
        'listings': all_listings,
        'search_query': search_query,
        'min': min,
        'max': max
    }
    
    return render(request, 'dashboard.html', context)
