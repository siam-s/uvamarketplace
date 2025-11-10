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
