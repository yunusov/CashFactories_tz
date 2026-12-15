import random

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import render
from django.views.generic import ListView, TemplateView
from pc_project.loguru_config import AppLogger
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.templatetags.static import static

logger = AppLogger().get_logger()



@login_required
def index(request):
    return render(request, 'index.html')

@login_required
def dice_roll(request):
    """Бросок виртуального кубика (1-6). Возвращает JSON."""
    value = random.randint(1, 6)
    image_url = static(f'images/d_{value}.png')
    logger.info(f"Dice rolled: {value} by user {request.user.username}")
    return JsonResponse({"value": value, "image_url": image_url})


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'profile.html'