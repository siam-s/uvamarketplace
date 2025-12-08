from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Message, Notification

@receiver(post_save, sender=Message)
def create_notification(sender, instance, created, **kwargs):
    if created:
        notification = Notification.objects.create(
            recipient=instance.receiver,
            actor=instance.sender,
            verb="sent you a new message",
            target_link=f"/chat/{instance.sender.username}/"
        )
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send) (
            f"user_notifications_{instance.receiver.id}",
            {
                "type": "send_notification",
                "message": notification.verb,
                "unread_count": Notification.objects.filter(recipient=instance.receiver, is_read=False).count(),
                "notification_id": notification.id,
                "actor_name": instance.sender.username,
            }
        )