import pytest
from django.conf import settings
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse_lazy
from rest_framework import status

REGISTER_URL = reverse_lazy("accounts:register")
LOGIN_URL = reverse_lazy("accounts:token_obtain_pair")
PASSWORD_RESET_REQUEST_URL = reverse_lazy("accounts:password_reset_request")

THROTTLE_REST_FRAMEWORK = {
    **settings.REST_FRAMEWORK,
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "register": "5/hour",
        "login": "5/minute",
        "password_reset": "3/hour",
    },
}


@override_settings(REST_FRAMEWORK=THROTTLE_REST_FRAMEWORK)
def test_registration_throttle(api_client):
    """The registration endpoint should be throttled after 5 requests per hour."""
    cache.clear()  # Clear the cache to reset throttle counters

    for _ in range(5):
        response = api_client.post(REGISTER_URL, {}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    response = api_client.post(REGISTER_URL, {}, format="json")

    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "Retry-After" in response


@override_settings(REST_FRAMEWORK=THROTTLE_REST_FRAMEWORK)
def test_login_throttle(api_client):
    """The login endpoint should be throttled after 5 requests per minute."""
    cache.clear()  # Clear the cache to reset throttle counters

    # The first 5 requests reach login validation.
    for _ in range(5):
        response = api_client.post(LOGIN_URL, {}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    # The 6th request should be throttled.
    response = api_client.post(LOGIN_URL, {}, format="json")

    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "Retry-After" in response


@pytest.mark.django_db
@override_settings(REST_FRAMEWORK=THROTTLE_REST_FRAMEWORK)
def test_password_reset_throttle(api_client):
    """The password-reset endpoint should be throttled after 3 requests per hour."""
    cache.clear()  # Clear the cache to reset throttle counters

    data = {"email": "unknown@example.com"}

    for _ in range(3):
        response = api_client.post(
            PASSWORD_RESET_REQUEST_URL,
            data,
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK

    response = api_client.post(PASSWORD_RESET_REQUEST_URL, data, format="json")

    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert "Retry-After" in response
