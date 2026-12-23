# conftest.py
from datetime import date

import pytest
from rest_framework.test import APIClient


@pytest.fixture
def profile(auth_user):
    from pc_app.models import Profile

    return Profile.objects.create(
        user=auth_user,
        name="Test Profile",
        birth_date=date(1990, 12, 22),
    )


@pytest.fixture
def auth_user(db):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_user(
        username="testuser",
        password="testpassword",
    )


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def mock_gigachat():
    from unittest.mock import MagicMock, patch

    mock_token = MagicMock()
    mock_token.json.return_value = {"access_token": "fake_token"}
    mock_token.raise_for_status.return_value = None

    mock_chat = MagicMock()
    mock_chat.json.return_value = {
        "choices": [{"message": {"content": "Тестовый гороскоп"}}]
    }
    mock_chat.raise_for_status.return_value = None

    with patch(
        "pc_app.views.view_horoscope.requests.post",
        side_effect=[mock_token, mock_chat],
    ) as m:
        yield m
        