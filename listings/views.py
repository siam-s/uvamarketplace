from django.shortcuts import render, get_object_or_404
from django.views import View
from .models import Listing
from .forms import ListingForm
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
<<<<<<< HEAD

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
=======
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView

class ListingCreateView(LoginRequiredMixin, CreateView):
    model = Listing
    form_class = ListingForm
    template_name = 'listing_create.html' 
    success_url = reverse_lazy('marketplace_dashboard') 

    def form_valid(self, form):
        form.instance.seller = self.request.user
        return super().form_valid(form)
class ListingUpdateView(LoginRequiredMixin, UpdateView):
    model = Listing
    form_class = ListingForm
    template_name = 'listing_create.html'
    success_url = reverse_lazy('marketplace_dashboard') 

    def get_queryset(self):
        return Listing.objects.filter(seller=self.request.user)
class ListingDeleteView(LoginRequiredMixin, DeleteView):
    model = Listing
    success_url = reverse_lazy('marketplace_dashboard') 

    def get_queryset(self):
        return Listing.objects.filter(seller=self.request.user)
class ListingDetailView(DetailView):
    model = Listing
    template_name = 'listing_detail.html'
>>>>>>> b141a53a59515b6dd0e654becf85894dab9b4803
