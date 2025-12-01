from django.db import models
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
import os
from datetime import datetime

def listing_media_upload_to(instance, filename):
    ext = filename.split('.')[-1]
    timestamp = datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M%S%f')
    return f"listings/{instance.listing.seller.username}_{timestamp}.{ext}"

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Listing(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.seller.username}"

class ListingMedia(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='media')
    file = models.FileField(upload_to=listing_media_upload_to)
    is_video = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Ensure only one video per listing
        if self.is_video:
            ListingMedia.objects.filter(listing=self.listing, is_video=True).exclude(pk=self.pk).delete()
        
        if self.pk:
            try:
                old = ListingMedia.objects.get(pk=self.pk)
                if old.file != self.file and default_storage.exists(old.file.name):
                    default_storage.delete(old.file.name)
            except ListingMedia.DoesNotExist:
                pass

        if self.file and hasattr(self.file, 'name'):
            ext = self.file.name.split('.')[-1]
            timestamp = datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M%S%f')
            self.file.name = f"listings/{self.listing.seller.username}_{timestamp}.{ext}"

        super().save(*args, **kwargs)