from django.shortcuts import render, get_object_or_404
from django.views import View
from .models import Listing
from .forms import ListingForm
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

@login_required
def create_listing(request):
    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES) 
        if form.is_valid():
            new_listing = form.save(commit=False)
            new_listing.seller = request.user
            new_listing.save()
            
            return redirect('marketplace_dashboard') 
    else:
        form = ListingForm()
        
    return render(request, 'listing_create.html', {'form': form})

def listing_detail(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    
    context = {
        'listing': listing,
    }
    
    return render(request, 'listing_detail.html', context)