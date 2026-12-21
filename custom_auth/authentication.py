from django.utils import timezone

from .models import APIToken


def get_authenticated_user(request):
    # Returns the user for a valid Bearer token, otherwise None.
    header = request.headers.get("Authorization", "")
    scheme, separator, raw_token = header.partition(" ")

    if not separator or scheme.lower() != "bearer":
        return None

    raw_token = raw_token.strip()
    if not raw_token or len(raw_token) > 256:
        return None

    token_hash = APIToken.hash_token(raw_token)

    token = (
        APIToken.objects
        .select_related("user")
        .filter(
            token_hash=token_hash,
            revoked_at__isnull=True,
            expires_at__gt=timezone.now(),
            user__is_active=True,
        )
        .first()
    )
    return token.user if token else None
