import json
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from .models import Listing, ListingMedia
from .forms import ListingForm, ListingMediaForm
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView
from notifications.models import Notification
from django.contrib.auth.models import User

@login_required
def create_listing(request):
    if request.method == 'POST':
        form = ListingForm(request.POST)
        
        if form.is_valid():
            new_listing = form.save(commit=False)
            new_listing.seller = request.user
            
            # Handle custom categories
            custom_cats = request.POST.get('custom_categories', '')
            if custom_cats:
                new_listing.custom_categories = custom_cats
            
            new_listing.save()
            form.save_m2m()  # Save many-to-many relationships

            images = request.FILES.getlist('media_files')
            for img in images:
                ListingMedia.objects.create(listing=new_listing, file=img, is_video=False)

            video = request.FILES.get('video_file')
            if video:
                ListingMedia.objects.create(listing=new_listing, file=video, is_video=True)

            # Notify all other users about the new listing
            other_users = User.objects.exclude(id=request.user.id)
            for user in other_users:
                Notification.objects.create(
                    recipient=user,
                    sender=request.user,
                    notification_type='listing',
                    title='New Listing Posted',
                    message=f'{request.user.username} posted "{new_listing.title}" for ${new_listing.price}',
                    link=f'/listings/{new_listing.pk}/'
                )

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
        custom_cats_list = []
        if self.object.custom_categories:
            try:
                custom_cats_list = json.loads(self.object.custom_categories)
            except (json.JSONDecodeError, TypeError):
                custom_cats_list = []
        
        context['existing_custom_categories'] = custom_cats_list
        # Also pass as JSON string for JavaScript
        context['existing_custom_categories_json'] = json.dumps(custom_cats_list)
        
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        
        if form.is_valid():
            listing = form.save(commit=False)
            
            # Handle custom categories
            custom_cats = request.POST.get('custom_categories', '')
            
            if custom_cats and custom_cats != '[]':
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