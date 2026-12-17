from django.urls import path

from pc_app.views import (
    dice_roll,
    health_check,
    index,
    tarot_draw,
)

urlpatterns = [
    path("health/", health_check, name="health_check"),

    path("", index, name="index"),
    path("", index, name="profile_edit"),
    path("", index, name="habit_add"),
    path("<int:pk>", index, name="habit_toggle"),
    path("<int:pk>", index, name="news_feedback"),
    path("tarot-draw/", tarot_draw, name="tarot_draw"),
    path("dice-roll/", dice_roll, name="dice_roll"),
    path("", index, name="signup"),

]