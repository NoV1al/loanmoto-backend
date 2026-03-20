from notifications.models import Notification


def create_notification(user, message, notification_type):

    Notification.objects.create(
        user=user,
        message=message,
        type=notification_type
    )