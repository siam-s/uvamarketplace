from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Profile


# Create your views here.
def login_view(request):
    return render(request, 'login.html')

@login_required(login_url="/app/login/")
def profile_view(request):
    profile = Profile(user = request.user)
    context = {"profile": profile}
    return render(request, 'profile.html', context)