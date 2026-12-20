# conftest.py
import pytest
from rest_framework.test import APIClient


@pytest.fixture
def auth_user(db):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_user(username="testuser", password="testpassword")

@pytest.fixture
def client():
    return APIClient()