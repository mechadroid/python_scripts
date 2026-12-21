# Lecture: Minimal Django Token Authentication

## Request flow

1. Client sends email and password to the login endpoint.
2. Django `authenticate()` calls the configured email backend.
3. The backend finds exactly one user and verifies the password using Django's password-hashing system.
4. The API generates a cryptographically random opaque token.
5. The database stores only the token's SHA-256 hash.
6. The raw token is returned once to the client.
7. The client sends `Authorization: Bearer <token>` on protected requests.
8. A view calls `get_authenticated_user()` to validate the token.
9. Logout sets `revoked_at`, making the token unusable.

## Design choices

**Opaque token:** A random secret with no user data encoded inside. Unlike a self-contained JWT, it can be revoked immediately through the database.

**Hash at rest:** The raw token is not stored. SHA-256 is suitable for a high-entropy random token; it is not a replacement for password hashing. User passwords remain handled by Django.

**Authentication backend:** Email lookup and password verification stay separate from the API view and use Django's standard authentication flow.

**No serializer:** The endpoints have a small, fixed JSON contract, so explicit validation and `JsonResponse` are sufficient.

## Production considerations

Add login rate limiting, monitoring, expired-token cleanup, secure client storage, and a deliberate browser security strategy. Design refresh tokens and MFA separately. Enforce unique email at the database level when email is the login identifier.
