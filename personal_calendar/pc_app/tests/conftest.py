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
