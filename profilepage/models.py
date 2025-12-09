import os
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.files.storage import default_storage
from django.core.validators import MinValueValidator, MaxValueValidator

def pfp_upload_to(instance, filename):
        ext = filename.split('.')[-1]  # get file extension
        filename = f"{instance.user.username}_pfp.{ext}"
        return os.path.join('pfps', filename) 

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE) 
    computing_id = models.CharField(max_length=10, null=True)
    is_verified_uva = models.BooleanField(default=False)
    bio = models.TextField(max_length=500, blank=True, default='') 
    pfp = models.ImageField(upload_to=pfp_upload_to, default='static/images/default_user.jpg', blank=True, null=True)

    def __str__(self):
        return f'{self.user.username}\'s Profile'
    
    def save(self, *args, **kwargs):
        try:
            old = Profile.objects.get(pk=self.pk)
        except Profile.DoesNotExist:
            old = None

        if old and old.pfp and "default_user.jpg" not in old.pfp.name:
            if default_storage.exists(old.pfp.name):
                default_storage.delete(old.pfp.name)

        # Force new filename even if user uploads same image
        if self.pfp and hasattr(self.pfp, 'name'):
            ext = self.pfp.name.split('.')[-1]
            self.pfp.name = f"pfps/{self.user.username}_pfp.{ext}"

        super().save(*args, **kwargs)

    @property
    def pfp_url(self):
        if self.pfp:
            return self.pfp.url
        return 'static/images/default_user.jpg'
    
    @property
    def average_rating(self):
        """Get average rating from all reviews"""
        from django.db.models import Avg
        result = self.user.reviews_received.aggregate(Avg('rating'))
        return result['rating__avg']
    
    @property
    def review_count(self):
        """Get total number of reviews"""
        return self.user.reviews_received.count()


class Review(models.Model):
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_given')
    reviewed_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_received')
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Prevent duplicate reviews from same user
        unique_together = ('reviewer', 'reviewed_user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reviewer.username} → {self.reviewed_user.username}: {self.rating}★"


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)