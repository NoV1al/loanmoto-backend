from accounts.models import User
from audit.services import log_action


def approve_user_verification(user_id, admin_user):

    user = User.objects.get(id=user_id)

    old_data = {
        "verification_status": user.verification_status
    }

    user.verification_status = "APPROVED"
    user.is_verified = True
    user.save()

    new_data = {
        "verification_status": user.verification_status
    }

    log_action(admin_user, "User Verified", user, old_data, new_data)

    return user


def reject_user_verification(user_id, admin_user):

    user = User.objects.get(id=user_id)

    old_data = {
        "verification_status": user.verification_status
    }

    user.verification_status = "REJECTED"
    user.is_verified = False
    user.save()

    new_data = {
        "verification_status": user.verification_status
    }

    log_action(admin_user, "User Verification Rejected", user, old_data, new_data)

    return user