import pytest

from pc_app.models import Profile


@pytest.mark.django_db
def test_create_profile(auth_user):
    """Создание профиля с валидными данными."""
    profile = Profile.objects.create(name="Test Profile", user=auth_user)
    assert profile.name == "Test Profile"
    assert profile.created_at is not None
    assert profile.updated_at is not None


@pytest.mark.django_db
def test_profile_str(auth_user):
    """__str__ возвращает name."""
    profile = Profile.objects.create(name="Display Name", user=auth_user)
    assert str(profile) == "Display Name"
