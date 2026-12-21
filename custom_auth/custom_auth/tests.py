import json
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .authentication import get_authenticated_user
from .models import APIToken


@override_settings(
    AUTHENTICATION_BACKENDS=["custom_auth.backends.EmailBackend"],
    API_TOKEN_TTL_SECONDS=3600,
)
class TokenAuthenticationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="sample",
            email="sample@example.com",
            password="Strong-test-password-123",
        )

    def login(self, email="sample@example.com", password="Strong-test-password-123"):
        return self.client.post(
            reverse("custom_auth:login"),
            data=json.dumps({"email": email, "password": password}),
            content_type="application/json",
        )

    def test_login_returns_token_and_stores_only_hash(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        raw_token = response.json()["access_token"]
        token = APIToken.objects.get(user=self.user)
        self.assertNotEqual(token.token_hash, raw_token)
        self.assertEqual(token.token_hash, APIToken.hash_token(raw_token))

    def test_invalid_password_is_rejected(self):
        self.assertEqual(self.login(password="incorrect").status_code, 401)

    def test_expired_token_is_rejected(self):
        raw_token = "token-for-expiry-test"
        APIToken.objects.create(
            user=self.user,
            token_hash=APIToken.hash_token(raw_token),
            expires_at=timezone.now() - timedelta(seconds=1),
        )
        request = self.client.get("/", HTTP_AUTHORIZATION=f"Bearer {raw_token}")
        self.assertIsNone(get_authenticated_user(request))

    def test_logout_revokes_token(self):
        raw_token = self.login().json()["access_token"]
        response = self.client.post(
            reverse("custom_auth:logout"),
            HTTP_AUTHORIZATION=f"Bearer {raw_token}",
        )
        self.assertEqual(response.status_code, 200)
        token = APIToken.objects.get(token_hash=APIToken.hash_token(raw_token))
        self.assertIsNotNone(token.revoked_at)
        request = self.client.get("/", HTTP_AUTHORIZATION=f"Bearer {raw_token}")
        self.assertIsNone(get_authenticated_user(request))

    def test_malformed_json_is_rejected(self):
        response = self.client.post(
            reverse("custom_auth:login"),
            data="{bad json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
