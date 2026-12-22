import pytest
from django.urls import reverse
from pc_project.loguru_config import AppLogger
from rest_framework import status

logger = AppLogger().get_logger()

@pytest.mark.django_db
def test_index_authenticated(client, auth_user):
    """Главная страница доступна аутентифицированному пользователю."""
    client.force_login(auth_user)
    url = reverse("index")
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK

    # Проверка, что используется правильный шаблон
    template_names = [t.name for t in response.templates]
    logger.info(f"test_index_authenticated index.html {template_names=}")
    assert "index.html" in template_names


@pytest.mark.django_db
def test_index_unauthenticated(client):
    """Главная страница перенаправляет анонимного пользователя на логин."""
    url = reverse("index")
    response = client.get(url)

    assert response.status_code == status.HTTP_302_FOUND
    assert "login" in response.url


@pytest.mark.django_db
def test_health_check(client):
    """Cтраница health_check доступна неаутентифицированному пользователю."""
    url = reverse("health_check")
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
