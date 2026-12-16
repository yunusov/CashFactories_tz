import json
import random
from functools import lru_cache
from json import JSONDecodeError

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static
from django.utils import timezone
from django.views.generic import TemplateView
from pc_project.loguru_config import AppLogger

from .models import Profile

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
    if not cards:
        return JsonResponse({"error": "Карты Таро недоступны"}, status=503)

    card = random.choice(cards)
    card_id = int(card.get("id", 0))
    now = timezone.now()
    sysdate = now.date()
    try:
        profile = get_object_or_404(Profile, user_id=request.user.id)

        if profile.last_tarot_draw_at and profile.last_tarot_draw_at.date() == sysdate:
            existing = _find_by_id(cards, profile.last_tarot_draw_id)
            if existing:
                return JsonResponse({"card": existing, "repeat": True})

        profile.last_tarot_draw_id = card_id
        profile.last_tarot_draw_at = now
        profile.save(update_fields=["last_tarot_draw_id", "last_tarot_draw_at"])

    except Http404 as e:
        logger.error(
            f"Profile for user {request.user.username} {request.user.id} not found but will be created"
        )
        profile = Profile(
            user=request.user,
            last_tarot_draw_id=card_id,
            last_tarot_draw_at=now,
        )
    finally:
        profile.save()

    logger.info(
        f"Tarot drawn: {card.get('name')} by user {request.user.username} {request.user.id}"
    )
    return JsonResponse({"card": card})


def _find_by_id(cards, card_id):
    """Безопасный поиск карты по id в списке."""
    if not cards or card_id is None:
        return None
    for card in cards:
        if isinstance(card, dict) and card.get("id") == card_id:
            return card
    return None


@lru_cache(maxsize=1)
def _load_tarot_cards():
    tarot_path = settings.BASE_DIR / "pc_app" / "data" / "tarot_cards.json"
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
    return data["cards"]


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "profile.html"
