from django.shortcuts import render, redirect
from django.http import HttpResponse
from listings.models import Listing

def index(request):
    if (request.user.is_authenticated):
        return redirect('marketplace_dashboard')
    return render(request, 'public.html')
def marketplace_dashboard(request):
    all_listings = Listing.objects.all().order_by('-created_at') 
    search_query = ''
    
    if 'q' in request.GET:
        q = request.GET.get('q')
        all_listings = all_listings.filter(title__icontains=q)
        search_query = q
    
    context = {
        'listings': all_listings,
        'search_query': search_query
    }
    
    return render(request, 'dashboard.html', context)
