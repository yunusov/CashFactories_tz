import pytest
from django.urls import reverse
from pc_project.loguru_config import AppLogger
from rest_framework import status

logger = AppLogger().get_logger()


@pytest.mark.django_db
def test_tarot_draw_authenticated(client, profile):
    """Первый выпуск карты Таро для аутентифицированного пользователя."""
    client.force_login(profile.user)
    url = reverse("tarot_draw")

    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "card" in data
    card = data["card"]
    logger.info(f"test_tarot_draw_authenticated {card=}")
    assert "id" in card
    assert "name" in card
    assert "arcana" in card
    assert "meaning" in card

    # Проверка, что профиль обновился
    profile.refresh_from_db()
    
    assert profile.last_tarot_draw_id == card["id"]
    assert profile.last_tarot_draw_at is not None


@pytest.mark.django_db
def test_tarot_draw_repeat_same_day(client, profile):
    """Повторный tirage в тот же день возвращает ту же карту с repeat=True."""
    client.force_login(profile.user)
    url = reverse("tarot_draw")

    # Первый tirage
    resp1 = client.get(url)
    assert resp1.status_code == status.HTTP_200_OK
    data1 = resp1.json()
    card1 = data1["card"]
    assert "repeat" not in data1 or data1.get("repeat") is not True

    # Второй tirage в тот же день
    resp2 = client.get(url)
    assert resp2.status_code == status.HTTP_200_OK
    data2 = resp2.json()
    assert data2.get("repeat") is True
    assert data2["card"]["id"] == card1["id"]
    assert data2["card"]["name"] == card1["name"]

    # Профиль не должен обновиться новым id
    profile.refresh_from_db()
    assert profile.last_tarot_draw_id == card1["id"]


@pytest.mark.django_db
def test_tarot_draw_unauthenticated(client):
    """Неавторизованный пользователь перенаправляется на логин."""
    url = reverse("tarot_draw")
    response = client.get(url)

    assert response.status_code == status.HTTP_302_FOUND
    assert "login" in response.url


@pytest.mark.django_db
def test_tarot_draw_card_structure(client, auth_user):
    """Структура карты соответствует ожидаемой."""
    client.force_login(auth_user)
    url = reverse("tarot_draw")

    response = client.get(url)
    assert response.status_code == status.HTTP_200_OK

    card = response.json()["card"]
    required_fields = {"id", "name", "arcana", "meaning"}
    assert required_fields.issubset(card.keys()), (
        f"Отсутствуют поля: {required_fields - card.keys()}"
    )
    assert isinstance(card["id"], int)
    assert isinstance(card["name"], str)
    assert isinstance(card["arcana"], str)
    assert isinstance(card["meaning"], str)
