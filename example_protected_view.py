from django.http import JsonResponse
from django.views.decorators.http import require_GET

from custom_auth.authentication import get_authenticated_user


@require_GET
def profile_api(request):
    user = get_authenticated_user(request)
    if user is None:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    return JsonResponse({"id": user.pk, "email": user.email})
