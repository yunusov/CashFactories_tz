from datetime import date, datetime, timedelta

import pytest
from dateutil.relativedelta import relativedelta
from django.urls import reverse
from pc_project.loguru_config import AppLogger
from rest_framework import status

from pc_app.models import Profile

logger = AppLogger().get_logger()


@pytest.mark.django_db
def test_create_profile(auth_user):
    """Создание профиля с валидными данными."""
    profile = Profile.objects.create(name="Test Profile", user=auth_user)
    assert profile.name == "Test Profile"
    assert profile.created_at is not None
    assert profile.updated_at is not None


@pytest.mark.django_db
def test_profile_edit(auth_user, client):
    """Редактирование профиля с валидными данными."""
    name = "Test Profile"
    birth_date = date(1990, 12, 22)
    interests = "чтение, спорт"
    interests_list = ["чтение", "спорт"]
    profile = Profile.objects.create(name=name, user=auth_user)
    client.force_login(auth_user)

    response = client.post(
        reverse("profile_edit"),
        data={
            "birth_date": birth_date.isoformat(),
            "interests": interests,
        },  # если API
    )
    profile.refresh_from_db(fields=["name", "created_at", "updated_at", "birth_date"])
    assert response.status_code == status.HTTP_302_FOUND

    assert profile.birth_date == birth_date
    assert profile.interests_list == interests_list


@pytest.mark.django_db
def test_profile_str(auth_user):
    """__str__ возвращает name."""
    profile = Profile.objects.create(name="Display Name", user=auth_user)
    assert str(profile) == "Display Name"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "date, error_msg",
    [
        (
            datetime.now() + timedelta(days=1),
            "{'birth_date': 'Дата рождения не может быть в будущем.'}",
        ),
        (
            datetime.now() - relativedelta(years=121),
            "{'birth_date': 'Возраст не может быть больше 120 лет!'}",
        ),
    ],
)
def test_profile_birth_date(date, error_msg, auth_user):
    """Проверка валидаций даты рождения"""
    try:
        Profile.objects.create(
            name="Display Name",
            user=auth_user,
            birth_date=date,
        )
        assert False
    except ValueError as e:
        assert str(e) == error_msg


@pytest.mark.django_db
def test_profile_age(auth_user):
    """Проверка вычисления возраста"""
    profile = Profile.objects.create(
        name="Test Profile",
        user=auth_user,
        birth_date=datetime.now() - relativedelta(years=5),
    )
    assert profile.age == 5


@pytest.mark.django_db
@pytest.mark.parametrize(
    "date, sign",
    [
        # Козерог
        (date(1990, 12, 22), "Козерог"),
        (date(1990, 12, 31), "Козерог"),
        (date(1990, 1, 1), "Козерог"),
        (date(1990, 1, 19), "Козерог"),
        # Водолей
        (date(1990, 1, 20), "Водолей"),
        (date(1990, 2, 18), "Водолей"),
        # Рыбы
        (date(1990, 2, 19), "Рыбы"),
        (date(1990, 3, 20), "Рыбы"),
        # Овен
        (date(1990, 3, 21), "Овен"),
        (date(1990, 4, 19), "Овен"),
        # Телец
        (date(1990, 4, 20), "Телец"),
        (date(1990, 5, 20), "Телец"),
        # Близнецы
        (date(1990, 5, 21), "Близнецы"),
        (date(1990, 6, 20), "Близнецы"),
        # Рак
        (date(1990, 6, 21), "Рак"),
        (date(1990, 7, 22), "Рак"),
        # Лев
        (date(1990, 7, 23), "Лев"),
        (date(1990, 8, 22), "Лев"),
        # Дева
        (date(1990, 8, 23), "Дева"),
        (date(1990, 9, 22), "Дева"),
        # Весы
        (date(1990, 9, 23), "Весы"),
        (date(1990, 10, 22), "Весы"),
        # Скорпион
        (date(1990, 10, 23), "Скорпион"),
        (date(1990, 11, 21), "Скорпион"),
        # Стрелец
        (date(1990, 11, 22), "Стрелец"),
        (date(1990, 12, 21), "Стрелец"),
    ],
)
def test_profile_zodiak_sign(date, sign, auth_user):
    """Проверка вычисления возраста"""
    profile = Profile.objects.create(
        name="Test Profile",
        user=auth_user,
        birth_date=date,
    )
    assert profile.zodiac_sign == sign
