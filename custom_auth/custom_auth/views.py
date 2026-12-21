import json
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import APIToken


MAX_LOGIN_BODY_BYTES = 8 * 1024


def _json_error(message, status):
    return JsonResponse({"success": False, "error": message}, status=status)


@csrf_exempt
@require_POST
def login_api(request):
    if len(request.body) > MAX_LOGIN_BODY_BYTES:
        return _json_error("Request body too large.", 413)

    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return _json_error("Request body must contain valid JSON.", 400)

    if not isinstance(payload, dict):
        return _json_error("JSON body must be an object.", 400)

    email = payload.get("email")
    password = payload.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return _json_error("Email and password are required.", 400)

    email = email.strip()
    if not email or len(email) > 254 or not password:
        return _json_error("Email and password are required.", 400)

    user = authenticate(request, email=email, password=password)
    if user is None:
        return _json_error("Invalid email or password.", 401)

    ttl_seconds = getattr(settings, "API_TOKEN_TTL_SECONDS", 604800)
    if not isinstance(ttl_seconds, int) or ttl_seconds <= 0:
        return _json_error("Authentication service is misconfigured.", 500)

    raw_token = secrets.token_urlsafe(32)
    expires_at = timezone.now() + timedelta(seconds=ttl_seconds)

    APIToken.objects.create(
        user=user,
        token_hash=APIToken.hash_token(raw_token),
        expires_at=expires_at,
    )

    return JsonResponse({
        "success": True,
        "token_type": "Bearer",
        "access_token": raw_token,
        "expires_at": expires_at.isoformat(),
        "user": {"id": user.pk, "email": user.email},
    })


@csrf_exempt
@require_POST
def logout_api(request):
    header = request.headers.get("Authorization", "")
    scheme, separator, raw_token = header.partition(" ")

    if not separator or scheme.lower() != "bearer" or not raw_token.strip():
        return _json_error("Valid Bearer token required.", 401)

    token_hash = APIToken.hash_token(raw_token.strip())
    updated = APIToken.objects.filter(
        token_hash=token_hash,
        revoked_at__isnull=True,
        expires_at__gt=timezone.now(),
    ).update(revoked_at=timezone.now())

    if not updated:
        return _json_error("Invalid, expired, or revoked token.", 401)

    return JsonResponse({"success": True, "message": "Logged out successfully."})
