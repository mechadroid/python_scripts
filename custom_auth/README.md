# Custom Django Token Authentication Library

A reusable, function-based Django API authentication example. It uses no Django REST Framework, serializers, JWT package, or third-party runtime dependency.

## Install

Copy `custom_auth/` into your Django project beside `manage.py`. Add the following to `settings.py` (merge with existing settings):

```python
INSTALLED_APPS += ["custom_auth"]

AUTHENTICATION_BACKENDS = [
    "custom_auth.backends.EmailBackend",
    "django.contrib.auth.backends.ModelBackend",
]

API_TOKEN_TTL_SECONDS = 604800  # 7 days
```

Include the URLs:

```python
from django.urls import include, path

urlpatterns = [
    path("api/auth/", include("custom_auth.urls")),
]
```

Then run:

```bash
python manage.py makemigrations custom_auth
python manage.py migrate
```

## API

`POST /api/auth/login/` with JSON `{"email":"user@example.com","password":"your-password"}` returns a Bearer token.

`POST /api/auth/logout/` with `Authorization: Bearer <token>` revokes that token.

Protect a view:

```python
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from custom_auth.authentication import get_authenticated_user

@require_GET
def profile_api(request):
    user = get_authenticated_user(request)
    if user is None:
        return JsonResponse({"error": "Unauthorized"}, status=401)
    return JsonResponse({"id": user.pk, "email": user.email})
```

Run tests with `python manage.py test custom_auth`.

## Important

- Email must identify exactly one user. Django's default User model does not enforce unique email. The backend fails closed if duplicate emails match. For production, enforce email uniqueness at the database level or adapt the backend.
- Use HTTPS only. Bearer tokens are credentials.
- Add rate limiting to login at the application, proxy, or API-gateway layer.
- Store tokens securely on clients. Browser storage choices require an XSS threat assessment; mobile clients should use platform-secure storage.
- This deliberately omits refresh tokens, MFA, CORS configuration, organization selection, and rate limiting.
- The login/logout endpoints are CSRF-exempt for Authorization-header API use. Do not move bearer tokens into cookies without revisiting CSRF protection.
