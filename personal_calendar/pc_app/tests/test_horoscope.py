import os

import pytest
from django.urls import reverse
from pc_project.loguru_config import AppLogger
from rest_framework import status

logger = AppLogger().get_logger()


@pytest.mark.django_db
def test_horoscope_today_authenticated_mock(mock_gigachat, client, profile):
    """Аутентифицированный пользователь получает гороскоп."""
    client.force_login(profile.user)
    response = client.post(
        reverse("horoscope_today"),
        data='{"year": 1990, "month": 10, "day": 10}',
        content_type="application/json",
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "horoscope" in data
    assert data["horoscope"] == "Тестовый гороскоп"


@pytest.mark.django_db
def test_horoscope_today_authenticated(client, profile):
    """Аутентифицированный пользователь получает гороскоп."""
    IS_CI = os.getenv("CI") == "true" or os.getenv("GITHUB_ACTIONS") == "true"

    if not IS_CI:
        client.force_login(profile.user)
        response = client.post(
            reverse("horoscope_today"),
            data='{"year": 1990, "month": 10, "day": 10}',
            content_type="application/json",
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "horoscope" in data
        assert data["horoscope"] is not None


@pytest.mark.django_db
def test_horoscope_today_unauthenticated(client):
    """Неавторизованный пользователь перенаправляется на логин."""
    response = client.post(
        reverse("horoscope_today"),
        data='{"year": 1990, "month": 10, "day": 10}',
        content_type="application/json",
    )

    assert response.status_code == 302
    assert "login" in response.url
