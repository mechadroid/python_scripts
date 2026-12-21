from django.contrib.auth import get_user_model
from django.contrib.auth.backends import BaseBackend


class EmailBackend(BaseBackend):
    # Email must match exactly one account. Ambiguous matches fail closed.
    def authenticate(self, request, username=None, password=None, email=None, **kwargs):
        identifier = email if email is not None else username

        if not isinstance(identifier, str) or not isinstance(password, str):
            return None

        identifier = identifier.strip()
        if not identifier:
            return None

        UserModel = get_user_model()

        try:
            user = UserModel._default_manager.get(email__iexact=identifier)
        except (UserModel.DoesNotExist, UserModel.MultipleObjectsReturned):
            # Perform a hash operation for unknown accounts to reduce timing differences.
            UserModel().set_password(password)
            return None

        if user.check_password(password) and getattr(user, "is_active", True):
            return user

        return None
