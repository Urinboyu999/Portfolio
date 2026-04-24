from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class Comment(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    comment = models.TextField(null=True)
    date = models.DateField(auto_now_add=True, null=True)
    time = models.TimeField(auto_now_add=True, null=True)
    
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', null=True, blank=True)
    image = models.ImageField(upload_to='user_img/', null=True, blank=True)
    
class Link(models.Model):
    email = models.CharField(max_length=255)
    linkendin = models.CharField(max_length=255)
    github = models.CharField(max_length=255)