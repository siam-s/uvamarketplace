import json
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from .models import Listing, ListingMedia
from .forms import ListingForm, ListingMediaForm
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView

@login_required
def create_listing(request):
    if request.method == 'POST':
        print("=== DEBUG INFO ===")
        print("POST data:", request.POST)
        print("custom_categories value:", request.POST.get('custom_categories', ''))
        print("==================")
        
        form = ListingForm(request.POST)
        
        if form.is_valid():
            new_listing = form.save(commit=False)
            new_listing.seller = request.user
            
            # Handle custom categories
            custom_cats = request.POST.get('custom_categories', '')
            print("Custom cats to save:", custom_cats)
            if custom_cats:
                new_listing.custom_categories = custom_cats
                print("Set custom_categories to:", new_listing.custom_categories)
            
            new_listing.save()
            print("After save, custom_categories:", new_listing.custom_categories)
            form.save_m2m()  # Save many-to-many relationships

            images = request.FILES.getlist('media_files')
            for img in images:
                ListingMedia.objects.create(listing=new_listing, file=img, is_video=False)

            video = request.FILES.get('video_file')
            if video:
                ListingMedia.objects.create(listing=new_listing, file=video, is_video=True)

            return redirect('marketplace_dashboard')
    else:
        form = ListingForm()
        media_form = ListingMediaForm()

    return render(request, 'listing_create.html', {'form': form, 'media_form': media_form})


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
    template_name = 'listing_update.html'
    success_url = reverse_lazy('marketplace_dashboard') 

    def get_queryset(self):
        return Listing.objects.filter(seller=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['media_form'] = ListingMediaForm()
        context['existing_media'] = self.object.media.all()
        
        # Parse existing custom categories for display
        if self.object.custom_categories:
            try:
                context['existing_custom_categories'] = json.loads(self.object.custom_categories)
            except (json.JSONDecodeError, TypeError):
                context['existing_custom_categories'] = []
        else:
            context['existing_custom_categories'] = []
        
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        
        if form.is_valid():
            listing = form.save(commit=False)
            
            # Handle custom categories
            custom_cats = request.POST.get('custom_categories', '')
            if custom_cats:
                listing.custom_categories = custom_cats
            else:
                listing.custom_categories = None
            
            listing.save()
            form.save_m2m()
            
            images = request.FILES.getlist('media_files')
            for img in images:
                ListingMedia.objects.create(listing=listing, file=img, is_video=False)
            
            video = request.FILES.get('video_file')
            if video:
                ListingMedia.objects.create(listing=listing, file=video, is_video=True)
            
            delete_media_ids = request.POST.getlist('delete_media')
            if delete_media_ids:
                ListingMedia.objects.filter(id__in=delete_media_ids, listing=listing).delete()
            
            return redirect(self.success_url)
        else:
            return self.form_invalid(form)


class ListingDeleteView(LoginRequiredMixin, DeleteView):
    model = Listing
    success_url = reverse_lazy('marketplace_dashboard') 

    def get_queryset(self):
        return Listing.objects.filter(seller=self.request.user)


class ListingDetailView(DetailView):
    model = Listing
    template_name = 'listing_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Parse custom categories JSON if it exists
        if self.object.custom_categories:
            try:
                context['custom_category_list'] = json.loads(self.object.custom_categories)
            except (json.JSONDecodeError, TypeError):
                context['custom_category_list'] = []
        else:
            context['custom_category_list'] = []
        
        return context