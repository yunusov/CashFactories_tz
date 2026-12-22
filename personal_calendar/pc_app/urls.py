from django.urls import path

from pc_app.views import (
    dice_roll,
    health_check,
    horoscope_today,
    index,
    interests_autocomplete,
    profile_edit,
    tarot_draw,
)

urlpatterns = [
    path("health/", health_check, name="health_check"),

    path("", index, name="index"),
    path("profile_edit/", profile_edit, name="profile_edit"),
    path("interests-autocomplete/", interests_autocomplete, name="interests_autocomplete"),
    path("horoscope_today/", horoscope_today, name="horoscope_today"),
    path("", index, name="habit_add"),
    path("<int:pk>", index, name="habit_toggle"),
    path("<int:pk>", index, name="news_feedback"),
    path("tarot-draw/", tarot_draw, name="tarot_draw"),
    path("dice-roll/", dice_roll, name="dice_roll"),
    path("", index, name="signup"),

]