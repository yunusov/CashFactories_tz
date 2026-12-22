from django.contrib.auth.decorators import login_required
from django.db import connection  # , reset_queries
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from pc_project.loguru_config import AppLogger
from rest_framework import status

from pc_app.models import Profile

logger = AppLogger().get_logger()


@login_required
def index(request):
    try:
        # reset_queries()
        profile = get_object_or_404(
            Profile.objects.prefetch_related("user_interests__interest"),
            user_id=request.user.id,
        )
        # for query in connection.queries:
        # logger.debug(f"SQL: {query['sql']}  [{query['time']}s]")
    except Http404:
        logger.error(
            f"Profile for user {request.user.username} {request.user.id} not found"
        )
        return render(request, "index.html")
    return render(
        request,
        "index.html",
        context={"profile": profile},
    )


# class ProfileView(LoginRequiredMixin, TemplateView):
# template_name = "profile.html"


def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse(
            {
                "status": "ok",
                "database": "connected",
                "timestamp": timezone.now(),
            },
            status=status.HTTP_200_OK,
        )
    except Exception as exc:
        return JsonResponse(
            {
                "status": "error",
                "database": str(exc),
                "timestamp": timezone.now(),
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
