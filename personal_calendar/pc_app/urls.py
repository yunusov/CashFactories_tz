from django.urls import path

from pc_app.views import index

urlpatterns = [
    path("", index, name="index"),
    path("", index, name="profile_edit"),
    path("", index, name="habit_add"),
    path("", index, name="habit_toggle"),
    path("", index, name="news_feedback"),
    path("", index, name="tarot_draw"),
    path("", index, name="dice_roll"),
    path("", index, name="signup"),

]