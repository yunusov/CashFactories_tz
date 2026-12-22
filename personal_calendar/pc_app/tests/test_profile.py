from datetime import date, datetime, timedelta

import pytest
from dateutil.relativedelta import relativedelta
from django.urls import reverse
from pc_project.loguru_config import AppLogger
from rest_framework import status

logger = AppLogger().get_logger()


@pytest.mark.django_db
def test_create_profile(profile):
    """Создание профиля с валидными данными."""
    assert profile.name == "Test Profile"
    assert profile.created_at is not None
    assert profile.updated_at is not None


@pytest.mark.django_db
def test_profile_edit(profile, client):
    """Редактирование профиля с валидными данными."""
    interests = "чтение,спорт"
    birth_date = date(1990, 10, 20)
    client.force_login(profile.user)

    response = client.post(
        reverse("profile_edit"),
        data={
            "birth_date": birth_date.isoformat(),
            "interests": interests,
        },
    )
    profile.refresh_from_db(fields=["birth_date"])
    assert response.status_code == status.HTTP_302_FOUND

    assert profile.birth_date == birth_date
    assert profile.interests_list == interests.split(",")


@pytest.mark.django_db
def test_profile_str(profile):
    """__str__ возвращает name."""
    assert str(profile) == "Test Profile"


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
def test_profile_birth_date(date, error_msg, profile):
    """Проверка валидаций даты рождения"""
    try:
        profile.birth_date=date
        profile.save()
        profile.refresh_from_db(fields=["birth_date"])
        assert False
    except ValueError as e:
        assert str(e) == error_msg


@pytest.mark.django_db
def test_profile_age(profile):
    """Проверка вычисления возраста"""
    profile.birth_date=datetime.now() - relativedelta(years=5)
    profile.save()
    profile.refresh_from_db(fields=["birth_date"])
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
def test_profile_zodiak_sign(date, sign, profile):
    """Проверка вычисления знака Зодиака"""
    profile.birth_date=date
    profile.save()
    profile.refresh_from_db(fields=["birth_date"])
    assert profile.zodiac_sign == sign
