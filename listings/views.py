from django.shortcuts import render, get_object_or_404
from django.views import View
from .models import Listing
from .forms import ListingForm
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView

class ListingListView(View):
    model = Listing
    context_object_name = 'listings'
    template_name = 'listings/listings_list.html'
    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(title__icontains=query).distinct()
        return queryset
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        return context
class ListingCreateView(LoginRequiredMixin, CreateView):
    model = Listing
    form_class = ListingForm
    template_name = 'marketplace/listing_create.html' 
    success_url = reverse_lazy('listing_list') 

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)