import pytest
from django.urls import reverse
from pc_project.loguru_config import AppLogger
from rest_framework import status

logger = AppLogger().get_logger()


@pytest.mark.django_db
def test_horoscope_today_authenticated(client, profile):
    """Аутентифицированный пользователь получает гороскоп."""
    client.force_login(profile.user)
    response = client.post(
        reverse("horoscope_today"),
        data={},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "horoscope" in data
    assert data["horoscope"] is not None


@pytest.mark.django_db
def test_horoscope_today_unauthenticated(client):
    """Неавторизованный пользователь перенаправляется на логин."""
    url = reverse("horoscope_today")
    response = client.get(url)

    assert response.status_code == 302
    assert "login" in response.url
