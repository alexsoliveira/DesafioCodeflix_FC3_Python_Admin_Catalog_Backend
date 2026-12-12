import base64
import os

import django
import dotenv
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.core.management import call_command

DEFAULT_ADMIN_ROLES = [
    "offline_access",
    "admin",
    "uma_authorization",
    "default-roles-codeflix",
]


def _ensure_rsa_env_keys() -> None:
    """Ensure AUTH_PUBLIC_KEY and AUTH_PRIVATE_KEY are available in env for tests."""
    dotenv.load_dotenv()
    if os.getenv("AUTH_PUBLIC_KEY") and os.getenv("AUTH_PRIVATE_KEY"):
        return

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv_der = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pub_der = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    os.environ["AUTH_PRIVATE_KEY"] = base64.b64encode(priv_der).decode("ascii")
    os.environ["AUTH_PUBLIC_KEY"] = base64.b64encode(pub_der).decode("ascii")


def _format_private_key(raw_key: str) -> bytes:
    if "-----BEGIN" in raw_key:
        return raw_key.encode("utf-8")
    return f"-----BEGIN PRIVATE KEY-----\n{raw_key}\n-----END PRIVATE KEY-----".encode("utf-8")


def generate_jwt_token(
    roles: list[str] | None = None,
    audience: str = "account",
) -> str:
    """Generate a signed RS256 JWT token mimicking Keycloak's payload structure."""
    _ensure_rsa_env_keys()
    raw_private_key = os.getenv("AUTH_PRIVATE_KEY", "")
    private_key = _format_private_key(raw_private_key)
    payload = {
        "aud": audience,
        "realm_access": {
            "roles": DEFAULT_ADMIN_ROLES if roles is None else roles,
        },
    }
    return jwt.encode(payload, private_key, algorithm="RS256")


def pytest_configure():
    """Configure Django settings before running tests."""
    _ensure_rsa_env_keys()
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.django_project.settings")
    django.setup()
    call_command("migrate", run_syncdb=True, verbosity=0)


@pytest.fixture(autouse=True)
def isolate_django_db(request):
    if "django_db" in request.keywords:
        call_command("flush", verbosity=0, interactive=False)

    yield


@pytest.fixture
def admin_token() -> str:
    return generate_jwt_token()


@pytest.fixture
def auth_client(admin_token: str):
    from rest_framework.test import APIClient

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token}")
    return client
