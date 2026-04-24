from django.urls import path
from . import views
from .views import CommentAPIView, LoginAPIView, RegisterAPIView, ProfileAPIView

urlpatterns = [
    path('', views.main, name='main'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    
    path('api/profile/', ProfileAPIView.as_view(), name='profile'),
    path('api/comment/', CommentAPIView.as_view(), name='camment-send'),
    path('api/login/', LoginAPIView.as_view(), name='login-form'),
    path('api/register/', RegisterAPIView.as_view(), name='register-form'),
]
