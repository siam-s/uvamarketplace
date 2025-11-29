from django.shortcuts import render, get_object_or_404
from django.views import View
from .models import Listing
from .forms import ListingForm
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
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