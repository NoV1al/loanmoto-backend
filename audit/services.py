from .models import AuditLog

def log_action(user, action_type, instance, old_data=None, new_data=None):
    AuditLog.objects.create(
        user=user,
        action_type=action_type,
        model_name=instance.__class__.__name__,
        object_id=instance.id,
        old_value=old_data,
        new_value=new_data
    )