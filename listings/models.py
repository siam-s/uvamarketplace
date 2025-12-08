from django.db import models
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from datetime import datetime, timezone

def listing_media_upload_to(instance, filename):
    ext = filename.split('.')[-1]
    timestamp = datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')
    return f"listings/{instance.listing.seller.username}_{timestamp}.{ext}"

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Listing(models.Model):
    CONDITION_CHOICES = [
        ('new', 'New'),
        ('like_new', 'Like New'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ]
    
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # New field for multiple categories
    categories = models.ManyToManyField(Category, blank=True, related_name='listings')
    custom_categories = models.TextField(blank=True, null=True, help_text="JSON string of custom categories")
    # New fields you wanted to add
    condition = models.CharField(
        max_length=20, 
        choices=CONDITION_CHOICES,
        blank=True,
        null=True
    )
    location = models.CharField(max_length=200, blank=True, null=True)
    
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
        super().save(*args, **kwargs)