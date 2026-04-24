from django.contrib import admin
from .models import Comment, Profile, Link
# Register your models here.

class CommentAdmin(admin.ModelAdmin):
    list_display = ('comment',)

admin.site.register(Comment, CommentAdmin)

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('image',)
    
admin.site.register(Profile, ProfileAdmin)

class LinkAdmin(admin.ModelAdmin):
    list_display = ('email', 'linkendin', 'github')
    
admin.site.register(Link, LinkAdmin)
