from dateutil.relativedelta import relativedelta
from django.db import models
from django.utils import timezone
from pydantic import ValidationError


class EntityBase(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        abstract = True


class Profile(EntityBase):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name="user")
    surname = models.CharField(max_length=100)
    last_tarot_draw_id = models.IntegerField(null=True, blank=True)
    last_tarot_draw_at = models.DateTimeField(null=True, blank=True)
    birth_date = models.DateField(
        null=True, blank=True,
        verbose_name="Дата рождения",
    )

    def clean(self):
        super().clean()
        sysdate = timezone.now().date()
        if self.birth_date:
            delta = relativedelta(sysdate, self.birth_date)
            if self.birth_date > sysdate:
                raise ValidationError({
                    'birth_date': 'Дата рождения не может быть в будущем.'
                })
            if delta.years >= 120:
               raise ValidationError({
                    'birth_date': 'Возраст не может быть больше 120 лет!'
                }) 
    @property
    def age(self):
        if not self.birth_date:
            return None
        today = timezone.now().date()
        return today.year - self.birth_date.year - (
            (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
        )

    @property
    def zodiac_sign(self):
        if not self.birth_date:
            return None
        m, d = self.birth_date.month, self.birth_date.day
        signs = [
            ((12, 22), (12, 31), "Козерог"), 
            ((1, 1), (1, 19), "Козерог"),
            ((1, 20), (2, 18), "Водолей"),
            ((2, 19), (3, 20), "Рыбы"),
            ((3, 21), (4, 19), "Овен"),
            ((4, 20), (5, 20), "Телец"),
            ((5, 21), (6, 20), "Близнецы"),
            ((6, 21), (7, 22), "Рак"),
            ((7, 23), (8, 22), "Лев"),
            ((8, 23), (9, 22), "Дева"),
            ((9, 23), (10, 22), "Весы"),
            ((10, 23), (11, 21), "Скорпион"),
            ((11, 22), (12, 21), "Стрелец"),
        ]
        for (sm, sd), (em, ed), name in signs:
            if (m == sm and d >= sd) or (m == em and d <= ed):
                return name
        return None


class Interest(EntityBase):
    """Справочник интересов (без привязки к пользователю)."""
    name = models.CharField(max_length=100, unique=True)


class UserInterest(models.Model):
    """Связь пользователя с интересом (вес для скоринговой адаптации)."""
    user = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="user_interests")
    interest = models.ForeignKey(Interest, on_delete=models.CASCADE, related_name="users")
    weight = models.FloatField(default=1.0, verbose_name="Вес интереса")

    class Meta:
        unique_together = ("user", "interest")

class Habit(EntityBase):
    """Привычка пользователя (шаблон)."""
    user = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="habits")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.user.username})"

class HabitLog(models.Model):
    """Отметка выполнения привычки на конкретную дату."""
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="logs")
    date = models.DateField()
    is_done = models.BooleanField(default=False)

    class Meta:
        unique_together = ("habit", "date")
        ordering = ["-date"]

class NewsSource(EntityBase):
    """Источник новостей (RSS-лента)."""
    url = models.URLField()
    is_active = models.BooleanField(default=True)
    last_fetched = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name


class NewsItem(models.Model):
    """Один новостной материал."""
    source = models.ForeignKey(NewsSource, on_delete=models.CASCADE, related_name="news_items")
    title = models.CharField(max_length=500)
    link = models.URLField()
    published_at = models.DateTimeField(null=True, blank=True)
    summary = models.TextField(blank=True)
    fetched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fetched_at"]


class UserNewsFeedback(models.Model):
    """Оценка пользователя: интересно / не интересно."""
    FEEDBACK_CHOICES = [("like", "Интересно"), ("dislike", "Не интересно")]
    user = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="news_feedback")
    news_item = models.ForeignKey(NewsItem, on_delete=models.CASCADE, related_name="feedback")
    feedback = models.CharField(max_length=10, choices=FEEDBACK_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "news_item")


class NewsAdaptation(models.Model):
    """Параметры адаптации подборки новостей (для сброса и хранения весов)."""
    user = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name="news_adaptation")
    interest_weights = models.JSONField(default=dict, verbose_name="Веса интересов")
    feedback_multiplier = models.FloatField(default=1.0)
    last_reset = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def reset(self):
        self.interest_weights = {}
        self.feedback_multiplier = 1.0
        self.save()
