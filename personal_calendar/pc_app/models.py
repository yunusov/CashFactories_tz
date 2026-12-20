from dateutil.relativedelta import relativedelta
from django.db import models
from django.utils import timezone


class EntityBase(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        abstract = True


class Profile(EntityBase):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name="user")
    surname = models.CharField(max_length=100, null=True, blank=True)
    last_tarot_draw_id = models.IntegerField(null=True, blank=True)
    last_tarot_draw_at = models.DateTimeField(null=True, blank=True)
    birth_date = models.DateField(
        null=True, blank=True,
        verbose_name="Дата рождения",
    )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        sysdate = timezone.now().date()
        if self.birth_date:
            delta = relativedelta(sysdate, self.birth_date)
            if self.birth_date > sysdate:
                raise ValueError({
                    'birth_date': 'Дата рождения не может быть в будущем.'
                })
            if delta.years > 120:
               raise ValueError({
                    'birth_date': 'Возраст не может быть больше 120 лет!'
                }) 
    @property
    def age(self):
        if not self.birth_date:
            return None
        today = timezone.now().date()
        result = today.year - self.birth_date.year - (
            (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
        )
        return max(result, 0)

    @property
    def zodiac_sign(self):
        if not self.birth_date:
            return None
        m, d = self.birth_date.month, self.birth_date.day

        # Козерог — переход через Новый год
        if (m == 12 and d >= 22) or (m == 1 and d <= 19):
            return "Козерог"
        # Водолей
        if (m == 1 and d >= 20) or (m == 2 and d <= 18):
            return "Водолей"
        # Рыбы
        if (m == 2 and d >= 19) or (m == 3 and d <= 20):
            return "Рыбы"
        # Овен
        if (m == 3 and d >= 21) or (m == 4 and d <= 19):
            return "Овен"
        # Телец
        if (m == 4 and d >= 20) or (m == 5 and d <= 20):
            return "Телец"
        # Близнецы
        if (m == 5 and d >= 21) or (m == 6 and d <= 20):
            return "Близнецы"
        # Рак
        if (m == 6 and d >= 21) or (m == 7 and d <= 22):
            return "Рак"
        # Лев
        if (m == 7 and d >= 23) or (m == 8 and d <= 22):
            return "Лев"
        # Дева
        if (m == 8 and d >= 23) or (m == 9 and d <= 22):
            return "Дева"
        # Весы
        if (m == 9 and d >= 23) or (m == 10 and d <= 22):
            return "Весы"
        # Скорпион
        if (m == 10 and d >= 23) or (m == 11 and d <= 21):
            return "Скорпион"
        # Стрелец
        if (m == 11 and d >= 22) or (m == 12 and d <= 21):
            return "Стрелец"

        return None

    @property
    def interests_list(self):
        return [ui.interest.name for ui in self.user_interests.all()]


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
