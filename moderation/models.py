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


class ReportCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Report(models.Model):
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reporter') 
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipient') 
    category = models.ForeignKey(ReportCategory, on_delete=models.CASCADE)
    reason = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)