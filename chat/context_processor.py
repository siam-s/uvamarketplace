from .models import Notification

def notifications(request):
    if request.user.is_authenticated:
        return {
            'notifications': request.user.notifications.all()[:5],
            'unread_count': request.user.notifications.filter(is_read=False).count()
        }
    return {'notifications': [], 'unread_count': 0}