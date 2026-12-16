# conftest.py
import pytest


@pytest.fixture
def auth_user(db):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_user(username="testuser", password="testpassword")
