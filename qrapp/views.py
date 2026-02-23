
from django.shortcuts import render, get_object_or_404, redirect
from .models import QRCode
import qrcode
from django.core.files import File
from io import BytesIO
from django.http import FileResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required(login_url='login')
def home(request):
    qr_obj = None
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        url = request.POST.get("url")

        qr = qrcode.make(url)
        buffer = BytesIO()
        qr.save(buffer)
        file_name = f"{name}_qr.png"

        qr_obj = QRCode(name=name, email=email, url=url)
        qr_obj.qr_image.save(file_name, File(buffer), save=True)

    return render(request, "qrapp/home.html", {"qr_obj": qr_obj})

def download_qr(request, pk):
    qr_obj = get_object_or_404(QRCode, pk=pk)
    qr_image = qr_obj.qr_image.open('rb')
    response = FileResponse(qr_image, content_type='image/png')
    response['Content-Disposition'] = f'attachment; filename="{qr_obj.name}_qr.png"'
    return response

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back!')
                return redirect('home')
            else:
                messages.error(request, 'Invalid email or password.')
        except User.DoesNotExist:
            messages.error(request, 'Invalid email or password.')
    
    return render(request, 'qrapp/login.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'qrapp/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'qrapp/register.html')
        
        user = User.objects.create_user(username=email, email=email, password=password)
        user.save()
        
        messages.success(request, 'Account created successfully! Please log in.')
        return redirect('login')
    
    return render(request, 'qrapp/register.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')
