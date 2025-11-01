from datetime import datetime, timezone
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth import logout
from moderation.models import Ban

class ModerationMiddleware():
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user

        if not request.user.is_authenticated:
            return self.get_response(request)

        bans = Ban.objects.filter(end_time__gt=datetime.now(timezone.utc)).filter(user=user)

        if bans.count() > 0:
            logout(request)
            messages.add_message(request, messages.WARNING, 'This account has been banned.')
            return redirect('/mod/banned')


        return self.get_response(request)