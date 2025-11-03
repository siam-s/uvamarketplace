from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Ban, Mute

@login_required
def mod_menu(request, username):
    user = User.objects.get(username=username)
    if not request.user.is_superuser or user.is_superuser:
        return redirect('/home')

    return render(request, "mod_menu.html", {'user': user})


@login_required
def action_user(request, username):
    user = User.objects.get(username=username)
    if not request.user.is_superuser or user.is_superuser:
        return redirect('/mod/home')
    
    reason = request.POST['reason']
    end_time = request.POST['end_time']
    if end_time == '': end_time = None

    if 'ban' in request.POST:
        ban = Ban(user=user, reason=reason, end_time=end_time)
        ban.save()
    elif 'mute' in request.POST:
        mute = Mute(user=user, reason=reason, end_time=end_time)
        mute.save()
    return redirect('/mod/home')

@login_required
def banned(request):
    return render(request, "banned.html")