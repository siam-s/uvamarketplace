from django.db import models
from django.contrib.auth.models import User

class Ban(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE) 
    end_time = models.DateTimeField(null=True, blank=True, default=None)
    reason = models.CharField(max_length=100)


class Mute(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE) 
    end_time = models.DateTimeField(null=True, blank=True, default=None)
    reason = models.CharField(max_length=100)
