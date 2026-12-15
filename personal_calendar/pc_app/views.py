import json
import random
from functools import lru_cache
from json import JSONDecodeError
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import render
from django.templatetags.static import static
from django.views.generic import ListView, TemplateView
from pc_project.loguru_config import AppLogger
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.conf import settings

logger = AppLogger().get_logger()


@login_required
def index(request):
    return render(request, "index.html")


@login_required
def dice_roll(request):
    """Бросок виртуального кубика (1-6). Возвращает JSON."""
    value = random.randint(1, 6)
    image_url = static(f"images/d_{value}.png")
    logger.info(f"Dice rolled: {value} by user {request.user.username}")
    return JsonResponse({"value": value, "image_url": image_url})


@login_required
def tarot_draw(request):
    """Вытягивает случайную карту Таро из локального JSON. Возвращает JSON."""
    cards = _load_tarot_cards()
    card = random.choice(cards)
    logger.info(f"Tarot drawn: {card.get('name')} by user {request.user.username}")
    return JsonResponse({"card": card})


@lru_cache(maxsize=1)
def _load_tarot_cards():
    tarot_path = settings.BASE_DIR / 'pc_app' / 'data' / 'tarot_cards.json'
    logger.info(tarot_path)
    try:
        with open(tarot_path, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, JSONDecodeError):
        data = {
            "cards": [
                {
                    "name": "Шут",
                    "arcana": "Старший Аркан",
                    "meaning": "Новые начинания, спонтанность",
                },
            ]
        }
    return data['cards']


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "profile.html"
