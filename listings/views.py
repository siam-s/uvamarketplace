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
        form = ListingForm(request.POST)
        media_form = ListingMediaForm(request.POST, request.FILES)
        if form.is_valid():
            new_listing = form.save(commit=False)
            new_listing.seller = request.user
            new_listing.save()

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
    template_name = 'listing_update.html'  # Changed to separate template
    success_url = reverse_lazy('marketplace_dashboard') 

    def get_queryset(self):
        return Listing.objects.filter(seller=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['media_form'] = ListingMediaForm()
        context['existing_media'] = self.object.media.all()
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        
        if form.is_valid():
            # Save the listing form
            listing = form.save()
            
            # Handle new image uploads
            images = request.FILES.getlist('media_files')
            for img in images:
                ListingMedia.objects.create(listing=listing, file=img, is_video=False)
            
            # Handle new video upload
            video = request.FILES.get('video_file')
            if video:
                ListingMedia.objects.create(listing=listing, file=video, is_video=True)
            
            # Handle media deletion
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