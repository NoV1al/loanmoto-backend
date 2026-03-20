from django.core.exceptions import PermissionDenied
from accounts.models import User
from django.core.exceptions import PermissionDenied

def require_role(user, allowed_roles):
    if user.role not in allowed_roles:
        raise PermissionDenied("You do not have permission to perform this action.")


def require_ownership(user, obj, owner_field="user"):

    owner = getattr(obj, owner_field, None)

    if owner != user:
        raise PermissionDenied("You do not have access to this resource.")

def enforce_loan_access(user, loan):
    # GM can access everything
    if user.role == User.Role.GM:
        return
    # Treasurer can view all loans
    if user.role == User.Role.TREASURER:
        return
    # Bookkeeper can view all loans (optional — your decision)
    if user.role == User.Role.BOOKKEEPER:
        return
    # Member → only their own loan
    if user.role == User.Role.MEMBER:
        if loan.application.member_id != user.id:
            raise PermissionDenied("Access denied.")
        return

    raise PermissionDenied("Invalid role.")

from django.core.exceptions import PermissionDenied
from accounts.models import User


def enforce_loan_access(user, loan):
    """
    Ensures the user has permission to access a loan.
    """

    # GM and Treasurer can access everything
    if user.role in [User.Role.GM, User.Role.TREASURER]:
        return True

    # Bookkeeper can access loans for payment processing
    if user.role == User.Role.BOOKKEEPER:
        return True

    # Member can only access their own loans
    if user.role == User.Role.MEMBER:
        if loan.application.user_id != user.id:
            raise PermissionDenied("You do not have access to this loan.")
        return True

    raise PermissionDenied("Access denied.")

def enforce_application_access(user, application):
    """
    Controls access to LoanApplication objects.
    """

    # GM can access everything
    if user.role == User.Role.GM:
        return

    # Treasurer can view all applications
    if user.role == User.Role.TREASURER:
        return

    # Bookkeeper should not approve/reject, but can view (optional)
    if user.role == User.Role.BOOKKEEPER:
        return

    # Member → only their own application
    if user.role == User.Role.MEMBER:
        if application.user != user:
            raise PermissionDenied("Access denied.")
        

def enforce_payment_access(user, payment):
    """
    Controls access to Payment objects.
    """

    # GM full access
    if user.role == User.Role.GM:
        return

    # Treasurer full access
    if user.role == User.Role.TREASURER:
        return

    # Bookkeeper can see payments they recorded (optional stricter rule)
    if user.role == User.Role.BOOKKEEPER:
        return

    # Member → only payments tied to their own loan
    if user.role == User.Role.MEMBER:
        if payment.loan.application.user != user:
            raise PermissionDenied("Access denied.")