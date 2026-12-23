from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from pc_project.loguru_config import AppLogger
from rest_framework import status

from pc_app.models import (
    Interest,
    Profile,
    UserInterest,
)

logger = AppLogger().get_logger()


@login_required
def profile_edit(request):
    try:
        profile = get_object_or_404(Profile, user_id=request.user.id)
    except Http404:
        logger.error(
            f"Profile for user {request.user.username} {request.user.id} not found"
        )
        profile = Profile(user=request.user)
        messages.info(request, "Профиль успешно создан! Заполните данные.")
        ctx = {
            "profile": profile,
            "is_editing": True,
        }
        return render(
            request,
            "index.html",
            ctx,
        )

    if request.method == "POST":
        birth_date = request.POST.get("birth_date")
        interests_raw = request.POST.get("interests", "")

        # Обновляем дату рождения
        if birth_date:
            profile.birth_date = birth_date

        # --- СОХРАНЕНИЕ ИНТЕРЕСОВ ---
        interests_list = [i.strip() for i in interests_raw.split(",") if i.strip()]

        # Удаляем старые связи пользователя с интересами
        UserInterest.objects.filter(user=profile).delete()

        # Создаём новые интересы (или берём существующие) и связываем с пользователем
        for name in interests_list:
            interest, _ = Interest.objects.get_or_create(name=name)
            UserInterest.objects.create(user=profile, interest=interest)
        # ---------------------------

        try:
            profile.save()
        except ValueError as e:
            error = f"Ошибка при сохранении профиля: {e}"
            logger.error(error)
            messages.error(request, error)
            ctx = {
                "profile": profile,
                "is_editing": True,
            }
            return render(
                request,
                "index.html",
                ctx,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        messages.success(request, "Профиль успешно обновлён!")

    return render(
        request,
        "index.html",
        {
            "profile": profile,
            "is_editing": False,
            # остальной контекст главной страницы (habits, news и т.д.)
        },
    )


@login_required
def interests_autocomplete(request):
    """Возвращает JSON со списком интересов для автодополнения."""
    q = request.GET.get("q", "").strip()
    qs = Interest.objects.all()
    if q:
        qs = qs.filter(name__icontains=q)
    qs = qs[:20]
    data = [{"id": i.id, "name": i.name} for i in qs]
    return JsonResponse(
        {"results": data},
        status=status.HTTP_200_OK,
    )
