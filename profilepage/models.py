from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE) 
    computing_id = models.CharField(max_length=10, null=True)
    is_verified_uva = models.BooleanField(default=False)
    bio = models.TextField(max_length=500, blank=True, default='') 
    pfp = models.ImageField(upload_to='pfps/', default='static/images/default_user.jpg', blank=True, null=True)

    def __str__(self):
        return f'{self.user.username}\'s Profile' 
    
    @receiver(post_save, sender=User)
    def create_profile(sender, instance, created, **kwargs):
        if created:
            user_profile = Profile(user=instance)
            user_profile.save() 

    @property
    def pfp_url(self):
        if self.pfp:
            return self.pfp.url
        return 'static/images/default_user.jpg'