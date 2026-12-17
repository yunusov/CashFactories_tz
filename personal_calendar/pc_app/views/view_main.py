
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from pc_project.loguru_config import AppLogger

logger = AppLogger().get_logger()


@login_required
def index(request):
    return render(request, "index.html")


# class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "profile.html"


def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse(
            {"status": "ok", "database": "connected", "timestamp": timezone.now()},
            status=200,
        )
    except Exception as exc:
        return JsonResponse(
            {"status": "error", "database": str(exc), "timestamp": timezone.now()},
            status=500,
        )
