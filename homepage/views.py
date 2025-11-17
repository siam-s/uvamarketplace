from django.shortcuts import render, redirect
from django.http import HttpResponse
from listings.models import Listing

def index(request):
    if (request.user.is_authenticated):
        return redirect('marketplace_dashboard')
    return render(request, 'public.html')
def marketplace_dashboard(request):
    all_listings = Listing.objects.all().order_by('-created_at') 
    
    context = {
        'listings': all_listings,
    }
    
    return render(request, 'dashboard.html', context)
