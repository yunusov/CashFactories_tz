# Память сессии — hangoff3.md

Этот файл — memory.md в папке проекта. При старте новой сессии агент обязан прочитать этот файл и продолжить с места остановки.

---

## 1. Статус проекта

### Текущий этап
Финальная стабилизация прототипа "Личный календарь и новости" перед сдачей тестового задания. Основной функционал реализован, тесты проходят, Docker-сборка настроена.

### Ключевые достижения
- Файлы ТЗ (`ЛИЧНЫЙ_КАЛЕНДАРЬ.md`, `СНАЧАЛА_ПРОЧИТАЙТЕ.md`) приведены к Markdown.
- Django-проект запущен: `personal_calendar/manage.py`, приложение `pc_app`.
- Реализованы плитки: профиль, календарь, привычки, новости, гороскоп, развлечения (Таро/кубик).
- Модели: `Profile`, `Interest`, `UserInterest`, `Habit`, `HabitLog`, `NewsSource`, `NewsItem`, `UserNewsFeedback`, `NewsAdaptation`.
- Авторизация Django: login/logout через встроенные представления + Bootstrap 5 шаблоны.
- Админка доступна через `/admin/`, суперпользователь создаётся через `createsuperuser --noinput`.
- Тесты: `test_profile.py`, `test_tarot.py`, `test_dice.py` (pytest-django).
- Docker: `Dockerfile`, `docker-compose.yml`, `entrypoint.sh` (ожидание БД, миграции, collectstatic, gunicorn).
- Исправлены критические ошибки: HTTPS/HTTP, CRLF в entrypoint.sh, ALLOWED_HOSTS, статика через WhiteNoise, `{% url %}` в JS, naive datetime, lru_cache со списком.

### Незавершённые этапы
- Финальное ручное тестирование всех сценариев приёмки из `docs/TASK.md`.
- Написание `README.md` с инструкцией запуска, правилами Таро/кубика и скриншотами.
- Сохранение истории работы с AI (диалоги) для приложения к сдаче.
- Проверка наличия скриншотов основных экранов.


## 2. Незавершённые запросы

| № | Задача | Статус | Комментарий |
|---|--------|--------|-------------|
| 1 | Проверить, что все view, на которые ссылаются шаблоны, существуют (`habit_add`, `habit_toggle`, `news_feedback`, `signup`, `horoscope_today`) | Открыто | В `view_main.py` есть не все; 일부 URL в `urls.py` могут вести на `index` |
| 2 | Завершить логику сохранения интересов в `profile_edit` (раскомментировать/дореализовать split по запятым, get_or_create Interest, создание UserInterest) | Открыто | В `view_main.py` код сохранения интересов закомментирован |
| 3 | Написать `README.md` согласно требованиям ТС | Открыто | Необходим для сдачи |
| 4 | Подготовить скриншоты основных экранов | Открыто | Необходимы для сдаче |
| 5 | Сохранить историю работы с AI (диалоги) и приложить к репозиторию | Открыто | Требование ТС |
| 6 | Пройти все 6 критериев приёмки из `docs/TASK.md` | Открыто | Требует ручной проверки |

## 3. Решения и обоснования

| Решение | Обоснование |
|---------|-------------|
| `Profile` через `OneToOneField` к `auth.User`, не кастомный `AbstractUser` | Проще для уже существующего проекта, не требует пересоздания таблиц пользователей |
| `prefetch_related('user_interests__interest')` для загрузки интересов | Связь идёт через промежуточную модель `UserInterest`, direkten `interests` нет |
| `WhiteNoise` для раздачи статики в Docker | Gunicorn не отдаёт статические файлы; `collectstatic` выполняется в `entrypoint.sh` при старте |
| `window.URLS` / `window.STATIC_URLS` для передачи Django-URL в JS | Теги `{% url %}` и `{% static %}` не обрабатываются в `.js` файлах |
| Таро: 1 карта в день, кубик: неограниченно с паузой 10 сек | Требование `docs/TASK.md` (раздел "Развлекательный блок") |
| `USE_TZ = True`, хранение `timezone.now()` (aware datetime) в `DateTimeField` | Избегает предупреждений Django о naive datetime |
| `pytest-django` с `DJANGO_SETTINGS_MODULE=pc_project.settings` | Стандартный подход для тестирования Django-приложений |
| `.env` не коммитится в репозиторий; ключи через переменные окружения | Требование безопасности из ТС |


## 4. Оставшиеся задачи

| Задача | Срок | Ответственный |
|--------|------|---------------|
| Довести `profile_edit` до полного сохранения интересов (разкомментировать код в `view_main.py`) | Немедленно | Агент |
| Проверить и при необходимости создать недостающие view: `habit_add`, `habit_toggle`, `news_feedback`, `signup`, `horoscope_today` | Немедленно | Агент |
| Проверить `urls.py` — все named URL, на которые ссылаются шаблоны, должны существовать | Немедленно | Агент |
| Написать `README.md` (запуск, проверка, данные, логика, внешние сервисы, ограничения) | Перед сдачей | Агент |
| Сделать скриншоты всех основных экранов | Перед сдачей | Агент |
| Сохранить историю диалогов с AI в файлы и приложить к репозиторию | Перед сдачей | Агент |
| Пройти 6 критериев приёмки из `docs/TASK.md` | Перед сдачей | Агент |


## 5. Ключевые договорённости

- Стек: Django + SQLite (локально), Django + PostgreSQL (Docker), Bootstrap 5, vanilla JS/CSS.
- Внешние данные: RSS через `feedparser` (бесплатно).
- AI: DeepSeek через OpenRouter free tier (опционально, с fallback на локальные шаблоны).
- Ключи API хранятся в `.env`, не попадают в репозиторий.
- Все действия пользователя сохраняются в SQLite после перезагрузки.
- Гороскоп, Таро и кубик помечены как «развлекательный контент», не выдаются за реальные новости.
- При сдаче не должны оставаться ключи, пароли и личные данные в коде и истории.


## 6. Пути к материалам

| Путь | Описание |
|------|----------|
| `j:/dev/python/CashFactories_tz/` | Корень репозитория |
| `j:/dev/python/CashFactories_tz/personal_calendar/manage.py` | Точка входа Django |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_project/settings.py` | Настройки Django |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/views/view_main.py` | Основные представления |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/models.py` | Модели БД |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/urls.py` | Маршруты |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/templates/index.html` | Главный шаблон кабинета |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/templates/include/profile.html` | Шаблон профиля (включается в index) |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/static/css/style.css` | Основные стили |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/static/js/profile.js` | JS профиля (интересы, теги) |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/static/js/main.js` | Основной JS |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_project/data/tarot_cards.json` | 78 карт Таро |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/tests/conftest.py` | Фикстуры pytest |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/tests/test_profile.py` | Тесты профиля |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/tests/test_tarot.py` | Тесты Таро |
| `j:/dev/python/CashFactories_tz/personal_calendar/pc_app/tests/test_dice.py` | Тесты кубика |
| `j:/dev/python/CashFactories_tz/docs/TASK.md` | Полное техническое задание |
| `j:/dev/python/CashFactories_tz/СНАЧАЛА_ПРОЧИТАЙТЕ.md` | Общие требования к сдаче |
| `j:/dev/python/CashFactories_tz/Dockerfile` | Сборка образа |
| `j:/dev/python/CashFactories_tz/docker-compose.yml` | Оркестрация веб + postgres |
| `j:/dev/python/CashFactories_tz/entrypoint.sh` | Скрипт запуска контейнера |
| `j:/dev/python/CashFactories_tz/pyproject.toml` | Настройки pytest и uv |
| `j:/dev/python/CashFactories_tz/hangoff1.md` | Общая история работы (кратко) |
| `j:/dev/python/CashFactories_tz/hangoff2.md` | Подробная хронология сессии |


Этот файл — memory.md в папке проекта. При старте новой сессии агент обязан прочитать этот файл и продолжить с места остановки.

