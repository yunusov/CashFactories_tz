from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views.generic import ListView, TemplateView
from pc_project.loguru_config import AppLogger
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

logger = AppLogger().get_logger()



@login_required
def index(request):
    logger.info("index")
    return render(request, 'index.html')


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'profile.html'