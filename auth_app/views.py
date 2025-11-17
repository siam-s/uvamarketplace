from django.shortcuts import redirect, render
from django.contrib.auth import logout
from allauth.socialaccount.providers.google.views import oauth2_login


# Create your views here.
def login_view(request):
    return render(request, 'login.html')
    
def logout_view(request):
    logout(request)
    return redirect('homepage')  # Redirect to homepage after logout
def google_direct_login(request):
    return oauth2_login(request)

def register_view(request):
    return render(request, 'register.html')

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login
from profilepage.models import Profile

def register_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        
        # Validation
        if not email:
            messages.error(request, 'Email is required.')
            return render(request, 'register.html')
        
        if not email.endswith('@virginia.edu'):
            messages.error(request, 'Please use a valid UVA email address.')
            return render(request, 'register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'An account with this email already exists.')
            return render(request, 'register.html')
        
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html')
        
        if len(password1) < 8:
            messages.error(request, 'Password must be at least 8 characters.')
            return render(request, 'register.html')
        
        # If username is provided, check if it's available
        if username:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username is already taken.')
                return render(request, 'register.html')
        else:
            # Use email prefix as username if not provided
            username = email.split('@')[0]
            # If that username exists, add a number
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
        
        try:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1
            )
            
            # Create profile
            Profile.objects.get_or_create(user=user)
            
            # Log the user in
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            
            messages.success(request, 'Account created successfully!')
            return redirect('homepage')
            
        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')
            return render(request, 'register.html')
    
    return render(request, 'register.html')
