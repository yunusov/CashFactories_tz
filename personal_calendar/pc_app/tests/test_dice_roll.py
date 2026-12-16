import pytest
from django.test import Client
from django.urls import reverse


@pytest.mark.django_db
def test_dice_roll_authenticated(client, auth_user):
    """Аутентифицированный пользователь получает корректный бросок кубика."""
    client.force_login(auth_user)
    url = reverse("dice_roll")

    response = client.get(url)

    assert response.status_code == 200
    data = response.json()
    assert "value" in data
    assert isinstance(data["value"], int)
    assert 1 <= data["value"] <= 6
    assert "image_url" in data


@pytest.mark.django_db
def test_dice_roll_unauthenticated(client):
    """Неавторизованный пользователь перенаправляется на логин."""
    url = reverse("dice_roll")
    response = client.get(url)

    assert response.status_code == 302
    assert "login" in response.url


@pytest.mark.django_db
def test_dice_roll_value_range(client, auth_user):
    """Значение кубика всегда находится в диапазоне 1–6."""
    client.force_login(auth_user)
    url = reverse("dice_roll")

    for _ in range(20):
        response = client.get(url)
        assert response.status_code == 200
        data = response.json()
        assert 1 <= data["value"] <= 6
