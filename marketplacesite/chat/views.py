from django.shortcuts import render, redirect
from django.http import HttpRequest, HttpResponse, StreamingHttpResponse
from django.contrib.auth.decorators import login_required
# Create your views here.

@login_required # Only logged-in users can access the chat page
def lobby(request: HttpRequest) -> HttpResponse:
    request.session['username'] = request.user.username
    return render(request, "lobby.html")

def room(request: HttpRequest, room_name: str) -> HttpResponse:
    return render(request, "chatroom.html", {'room_name': room_name})