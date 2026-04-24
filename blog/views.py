from django.shortcuts import render, get_object_or_404, redirect
from django.template import loader
from django.http import HttpResponse
from .serializers import CommentSerializer
from .models import Comment, Profile, Link
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.permissions import IsAuthenticated
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required


# Create your views here.

from django.contrib.auth.decorators import login_required

# Create your views here.

@login_required(login_url='/login/')
def main(request):
    if request.method == 'POST':
        comment = request.POST.get('comment')
    
        if comment:
            Comment.objects.create(author=request.user, comment=comment)
            return redirect('main')
        else:
            messages.error(request, 'Text kiriting')

    templates = loader.get_template('main.html')
    comment = Comment.objects.all().order_by('-id')
    link = Link.objects.all()
    context = {
        'comment': comment,
        'link': link,
        'user': request.user,
    }
    return HttpResponse(templates.render(context, request))

@login_required(login_url='/login/')
def profile_view(request):
    user = request.user
    profile, created = Profile.objects.get_or_create(user=user)

    if request.method == 'POST':
        if 'account_delete' in request.POST:
            user.delete()
            messages.success(request, "Hisobingiz o'chirildi.")
            return redirect('login')
        
        username = request.POST.get('username')
        email = request.POST.get('email')
        image = request.FILES.get('image')

        if username and username != user.username:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Bu username band')
            else:
                user.username = username

        if email and email != user.email:
            if User.objects.filter(email=email).exists():
                messages.error(request, 'Bu email band')
            else:
                user.email = email
        
        user.save()

        if image:
            profile.image = image
            profile.save()

        messages.success(request, "Ma'lumotlar yangilandi!")
        return redirect('/profile/')

    templates = loader.get_template('profile.html')
    context = {
        'profile': profile,
        'user': request.user,
    }
    return HttpResponse(templates.render(context, request))
    
class ProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        profile, created = Profile.objects.get_or_create(user=request.user)
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'Messages':'Rasm yuklandi',
                'image': serializer.data['image'],
                }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

def register_view(request):
    if request.user.is_authenticated:
        return redirect('main')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            messages.error(request, 'Parol togri kelmadi')
        elif not email.lower().endswith('@gmail.com'):
            messages.error(request, 'Gmail togri kiriting')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Bu username mavjud')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Bu email mavjud')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            return redirect('main')
        
    templates = loader.get_template('register.html')
    return HttpResponse(templates.render({}, request))

def login_view(request):
    if request.user.is_authenticated:
        return redirect('main')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', '/')
            return redirect(next_url)
        else:
            messages.error(request, 'Login yoki parol xato')

    templates = loader.get_template('login.html')
    return HttpResponse(templates.render({}, request))


def logout_view(request):
    logout(request)
    return redirect('login')

class CommentAPIView(APIView):
    def get(self,request):
        comment = Comment.objects.all()
        serializer = CommentSerializer(comment, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class RegisterAPIView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if User.objects.filter(username=username).exists():
            return Response({"ADMIN":"Bu foydalanuvchi mavjud"}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, password=password)
        refresh = RefreshToken.for_user(user)
        return Response({
            'ADMIN': 'Siz muffaqiyatli royxatdan otingiz',
            'refresh': str(refresh),
            'access': str(refresh.access_token)
        }, status=status.HTTP_201_CREATED)
        

class LoginAPIView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)

        if user is not None:
            refresh = RefreshToken.for_user(user)
            templates = loader.get_template('main.html')
            return Response({
                'msg': 'Tizimga kirildi',
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            }, status=status.HTTP_200_OK)

        else:
            return Response({
                'error': 'Username yoki parol xato!'
            }, status=status.HTTP_401_UNAUTHORIZED)
