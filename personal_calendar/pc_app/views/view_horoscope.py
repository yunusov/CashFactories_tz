
from datetime import date

import requests
from django.conf import settings as django_settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods
from pc_project.config import settings
from pc_project.loguru_config import AppLogger
from rest_framework import status

from pc_app.models import Profile

logger = AppLogger().get_logger()

# CA-сертификаты для SSL-верификации
_OAUTH_CA_CERT = django_settings.BASE_DIR / "pc_app" / "data" / "sber_ca.crt"
_API_CA_CERT = django_settings.BASE_DIR / "pc_app" / "data" / "giga_chat_ca.crt"


def _get_gigachat_token():
    """Получить токен GigaChat."""
    headers = settings.get_auth_header()
    payload = settings.get_auth_payload()
    response = requests.post(
        settings.AUTH_URL,
        headers=headers,
        data=payload,
        verify=_OAUTH_CA_CERT,
    )
    response.raise_for_status()
    return response.json()["access_token"]


@require_http_methods(["POST"])
@login_required
def horoscope_today(request):
    import json
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    profile = get_object_or_404(Profile, user_id=request.user.id)
    logger.info(f"HoroScope today requested by User :{request.user}, {data=}")
    horoscope_date = date(data.get('year'), data.get('month'), data.get('day'))
    try:
        token = _get_gigachat_token()
        response = requests.post(
            settings.API_URL,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json={
                "model": "GigaChat-3-Ultra",
                "messages": [
                    {
                        "role": "system",
                        "content": "Ты - могущественный астролог-предсказатель. Задача: дать краткий прогноз человеку в зависимости от знака Зодиака, даты рождения и даты дня прогноза. Ответ умести в 150 слов.",
                    },
                    {
                        "role": "user",
                        "content": f"Дай гороскоп для человека {profile.zodiac_sign} родившегося {profile.birth_date} на {horoscope_date}",
                    },
                ],
                "stream": False,
            },
            verify=_API_CA_CERT,
        )
        json = response.json()
        response.raise_for_status()
        ctx = {
            "horoscope": json["choices"][0]["message"]["content"],
            "zodiac_sign": profile.zodiac_sign,
        }
        return JsonResponse(ctx)

    except requests.exceptions.RequestException as e:
        logger.error(f"GigaChat API error: {e}")
        ctx = {
            "horoscope": "",
            "zodiac_sign": "",
        }
        return JsonResponse(
            ctx,
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    except Exception as e:
        logger.error(f"Unexpected error in horoscope_today: {e}")
        ctx = {
            "horoscope": "",
            "zodiac_sign": "",
        }
        return JsonResponse(
            ctx,
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
