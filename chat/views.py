from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest, HttpResponse
from django.contrib.auth.decorators import login_required
from .models import ChatRoom
from django.contrib.auth.models import User
from moderation.models import Mute
from datetime import datetime, timezone
from .models import ChatRoom, Message, Notification
from django.views.decorators.http import require_POST
from django.http import JsonResponse

# Create your views here.

@login_required # Only logged-in users can access the chat page
def lobby(request: HttpRequest) -> HttpResponse:
    request.session['username'] = request.user.username
    rooms = ChatRoom.objects.filter(members=request.user).order_by('name')
    rooms_data = []
    for room in rooms:
        display_name = room.name
        if not room.is_group and room.name.startswith('pm_'):
            try:
                other_user = room.members.exclude(id=request.user.id).get()
                display_name = other_user.username
            except User.DoesNotExist:
                display_name = "User Not Found"
            except Exception:
                pass 
        
        rooms_data.append({
            'room': room,
            'display_name': display_name
        })
    all_users = User.objects.exclude(id=request.user.id).order_by('username')
    return render(request, "lobby.html", {'rooms': rooms_data, 'all_users': all_users, 'user': request.user})

@login_required
def room(request: HttpRequest, unique_id: str) -> HttpResponse:
    room = get_object_or_404(ChatRoom, unique_id=unique_id, members=request.user)
    mutes = Mute.objects.filter(end_time__gt=datetime.now(timezone.utc)).filter(user=request.user)
    is_muted = mutes.count() > 0
    
    messages = Message.objects.filter(room=room).order_by('timestamp')

    display_title = room.name
    if not room.is_group and room.name.startswith('pm_'):
        other_users = room.members.exclude(id=request.user.id)
        if other_users.exists():
            display_title = other_users.first().username 
            
    return render(request, "room.html", {
        'room': room, 
        'is_muted': is_muted,
        'messages': messages,
        'display_title': display_title,
    })

@login_required
def start_private_chat(request, username):
    other_user = get_object_or_404(User, username=username)
    room_name = f"pm_{min(request.user.id, other_user.id)}_{max(request.user.id, other_user.id)}"
    room, created = ChatRoom.objects.get_or_create(name=room_name, is_group=False)
    room.members.add(request.user, other_user)
    return redirect('room', unique_id=room.unique_id)

@login_required
def ban_user(request, username):
    user_to_ban = get_object_or_404(User, username=username)
    user_to_ban.is_active = False
    user_to_ban.save()
    return redirect('lobby')

@login_required
def create_group_chat(request):
    if request.method == 'POST':
        group_name = request.POST.get('group_name')
        member_ids = request.POST.getlist('members')
        members = User.objects.filter(id__in=member_ids)
        group_room = ChatRoom.objects.create(name=group_name, is_group=True)
        group_room.members.add(request.user, *members)
        return redirect('room', unique_id=group_room.unique_id)
    else:
        all_users = User.objects.exclude(id=request.user.id)
        return render(request, "create_group_chat.html", {'all_users': all_users})

@login_required
def mark_and_redirect(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notification.is_read = True
    notification.save()
    return redirect(notification.target_link)
    
@login_required
@require_POST
def leave_chat(request, room_name):
    try:
        # Changed from Room to ChatRoom
        room = ChatRoom.objects.get(name=room_name)
        
        # Remove user from room members
        room.members.remove(request.user)
        
        # If room is now empty, delete it
        if room.members.count() == 0:
            room.delete()
        
        return JsonResponse({'success': True})
    except ChatRoom.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Room not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)