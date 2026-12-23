# Подробная история запросов и работы в сессии

## Хронология сессии


### 1. Локальный сервер и сеть

**Запрос:** Проблема с доступом к серверу. Логи:
```
[14/Dec/2026 14:52:57] You're accessing the development server over HTTPS, but it only supports HTTP.
[14/Dec/2026 14:52:57] code 400, message Bad request version ('\\x00\xf0<"...')
```

**Причина:** Браузер подключался к Python-серверу разработки по HTTPS, а сервер (`runserver`) работает только по HTTP.

**Решение:**
- Открывать адрес с `http://` вместо `https://` (например, `http://127.0.0.1:8000`).
- Если браузер подменяет http на https (HSTS): очистить кэш через `chrome://net-internals/#hsts` или использовать режим инкогнито.
- При необходимости HTTPS — запускать сервер с `ssl_context='adhoc'` (Flask) или `django-sslserver` (Django).

**Запрос:** Не пускает на `https://127.0.0.1:8000/`.

**Решение:** Указано открывать `http://127.0.0.1:8000`, проверить вывод сервера (`Running on http://...`), очистить HSTS или использовать инкогнито.

**Запрос:** Как в настройках Django отключить редирект на HTTPS?

**Решение:**
```python
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
```
Уточнено: встроенный сервер `runserver` не поддерживает HTTPS вообще — он работает только по HTTP.

**Запрос:** Аналог `chrome://net-internals/` в VS Code.

**Решение:** В VS Code нет прямого аналога. Очищать HSTS нужно в обычном браузере (Chrome/Edge) по адресу `chrome://net-internals/#hsts` или использовать режим инкогнито.

**Запрос:** Как разрешить подключаться к приложению из локальной сети?

**Решение:**
1. Запуск: `python manage.py runserver 0.0.0.0:8000`.
2. В `settings.py`: `ALLOWED_HOSTS = ['*']` (для разработки).
3. Узнать локальный IP (`ipconfig`), открывать с другого устройства `http://192.168.x.x:8000`.
4. Открыть порт 8000 в брандмауэре Windows.

### 2. Авторизация Django

**Запрос:** Как подключить встроенную авторизацию?

**Решение:**
- Проверить `INSTALLED_APPS`: `django.contrib.auth`, `django.contrib.contenttypes`, `django.contrib.sessions`, `django.contrib.messages`.
- Проверить `MIDDLEWARE`: `SessionMiddleware`, `AuthenticationMiddleware`, `MessageMiddleware`.
- Применить миграции: `python manage.py migrate`.
- Подключить URL: `path('accounts/', include('django.contrib.auth.urls'))`.
- Доступные адреса: `/accounts/login/`, `/accounts/logout/`, `/accounts/password_change/`, `/accounts/password_reset/` и др.
- Создать шаблоны в `templates/registration/`: `login.html`, `logout.html`, и т.д.
- Защита представлений: декоратор `@login_required`, миксин `LoginRequiredMixin`.
- Перенаправления: `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`.
- Суперпользователь: `python manage.py createsuperuser`.
- Кастомная модель пользователя (опционально): наследование от `AbstractUser`, `AUTH_USER_MODEL`.

**Запрос:** Сгенерировать красивые шаблоны для форм login и logout с Bootstrap.

**Решение:**
- `base.html` с Bootstrap 5 CDN, навигацией, алертами сообщений.
- `login.html`: форма входа с полями username/password, кнопкой «Войти», ссылкой «Забыли пароль».
- `logout.html`: страница подтверждения выхода с POST-формой.
- `settings.py`: `LOGOUT_REDIRECT_URL`, `LOGIN_REDIRECT_URL`.

**Проблема:** `Method Not Allowed (GET): /accounts/logout/` (405).

**Причина:** Встроенный `LogoutView` принимает только POST-запросы. Браузер при переходе по ссылке отправляет GET.

**Решение:** Выход только через форму с `method="post"` + `{% csrf_token %}`. Ссылка `<a href="...">` заменена на форму с кнопкой.


### 3. Шаблоны и CSS

**Запрос:** Как подключить свои шаблоны?

**Решение:**
- В `settings.py` в `TEMPLATES` → `DIRS` добавить `BASE_DIR / 'templates'`.
- `APP_DIRS = True` для поиска внутри приложений.
- Структура: `templates/base.html`, `templates/registration/login.html`, внутри приложения `app/templates/app/name.html`.
- Наследование: `{% extends 'base.html' %}`, блоки `{% block content %}`.

**Запрос:** Сгенерировать красивые шаблоны для форм login и logout с Bootstrap.

**Решение:**
- `base.html` с Bootstrap 5 CDN, навигацией, алертами сообщений.
- `login.html`: форма входа с полями username/password, кнопкой «Войти», ссылкой «Забыли пароль».
- `logout.html`: страница подтверждения выхода с POST-формой.
- `settings.py`: `LOGOUT_REDIRECT_URL`, `LOGIN_REDIRECT_URL`.

**Проблема:** `Method Not Allowed (GET): /accounts/logout/` (405).

**Причина:** Встроенный `LogoutView` принимает только POST-запросы. Браузер при переходе по ссылке отправляет GET.

**Решение:** Выход только через форму с `method="post"` + `{% csrf_token %}`. Ссылка `<a href="...">` заменена на форму с кнопкой.

**Запрос:** Модель не находит templates в приложении.

**Решение:**
- Структура: `ваше_приложение/templates/ваше_приложение/имя.html`.
- Проверка `INSTALLED_APPS` — приложение должно быть списке.
- В `TEMPLATES` должен быть `'APP_DIRS': True`.
- В коде обращаться по пути `'ваше_приложение/имя.html'`.
- Диагностика: исключение `TemplateDoesNotExist` показывает пути поиска.

**Запрос:** Сделать меню всегда на странице при прокрутке.

**Решение:** В `style.css`:
```css
.navbar {
    position: sticky;
    top: 0;
    z-index: 1030;
}
```
Или `position: fixed` с `padding-top` у `body`.

**Запрос:** Сделать меню растянутым по ширине страницы.

**Решение:**
```css
.navbar {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    z-index: 1030;
}
body {
    padding-top: 72px;
}
```

**Запрос:** Футер перекрывается карточками / футер не в конце страницы на форме login.

**Решение:**
```css
html { height: 100%; }
body {
    margin: 0;
    display: flex;
    flex-direction: column;
    min-height: 100vh;
    padding-top: 72px;
    box-sizing: border-box;
}
.container { flex: 1; }
footer { position: relative; z-index: 10; }
```
Важно: весь контент обернуть в `.container`, добавить `<footer>` с классом `mt-auto`.

**Запрос:** Фон страниц неградиентным.

**Решение:** В `style.css`:
```css
body {
    background-color: #f8f9fa;  /* вместо linear-gradient */
}
```

### 4. Модели Django

**Запрос:** Как через модель расширить стандартную таблицу `auth_user`?

**Решение (3 способа):**
1. **`OneToOneField` профиль** — для уже существующего проекта.
2. **Кастомная модель пользователя** (`AbstractUser` + `AUTH_USER_MODEL`) — для нового проекта.
3. **Прокси-модель** — только методы, без новых полей в БД.

**Запрос:** Проанализировать модели согласно заданию `docs/TASK.md`.

**Проблемы в исходных моделях:**
- `EntityBase` не нужен для всех сущностей.
- `PcUser` не расширяет `AbstractUser`, нет возраста/знака зодиака.
- `Interest` дублируется на каждого пользователя (нужен `ManyToMany` через справочник).
- `Habit` — заглушка.
- `User_Habit` и `Personal_Calendar` — запутанная структура.
- Отсутствуют модели новостей, обратной связи, параметров адаптации.

**Предложенная структура:**
- `PcUser(AbstractUser)` — `birth_date`, свойства `age`, `zodiac_sign`.
- `Interest` — справочник интересов.
- `UserInterest` — связь пользователь-интерес с весом.
- `Habit` — привычка пользователя.
- `HabitLog` — отметка выполнения на дату (`unique_together` habit+date).
- `NewsSource`, `NewsItem`, `UserNewsFeedback`, `NewsAdaptation`.

**Запрос:** Ошибки миграции `fields.E304` (clash reverse accessor).

**Решение:** Переопределить `groups` и `user_permissions` в `PcUser` с уникальными `related_name`:
```python
groups = models.ManyToManyField('auth.Group', related_name='pcuser_set', blank=True)
user_permissions = models.ManyToManyField('auth.Permission', related_name='pcuser_set', blank=True)
```

**Запрос:** Генерация методов `dice_roll` и `tarot_draw` в `views.py`.

**Решение:** Добавлены view с `@login_required`, возвращающие `JsonResponse`.

**Запрос:** Фон страниц неградиентным.

**Решение:** Заменён `linear-gradient` на `background-color: #f8f9fa`.


### 5. Развлекательный блок (Таро, кубик, гороскоп)

**Запрос:** Сгенерировать `tarot_cards.json`.

**Решение:** Создан JSON с 78 картами (22 Старших Аркана + 56 Младших), каждое с полями `id`, `name`, `arcana`, `suit`, `meaning`.

**Запрос:** Ошибка `TypeError: unhashable type: 'list'` в `tarot_draw`.

**Причина:** `@lru_cache` на функции `_find_by_id(cards, card_id)` — список `cards` не хешируемый.

**Решение:** Убран `@lru_cache` с `_find_by_id`. Поиск карты через цикл `for`.

**Запрос:** Можно ли сделать переменную `data` глобальной, чтобы не читать с диска?

**Решение:** Не стоит в Django (много процессов, кэш сбрасывается). Лучше `functools.lru_cache` на функцию загрузки или Django cache framework.

**Запрос:** Как сделать разную картинку кубика в зависимости от броска?

**Решение:**
- Файлы `dice1.png` … `dice6.png` в `static/images/`.
- View возвращает `image_url`.
- JS подставляет `data.image_url` в `src` картинки.

**Запрос:** Улучшить строку формирования HTML результата кубика.

**Решение:** Замена конкатенации строк на template literals (обратные кавычки), устранён дублирующийся `id="diceImg"`.

**Запрос:** Настроить шрифт для блоков Таро.

**Решение:** Google Fonts (`Cinzel`, `Lora`), CSS-классы `.tarot-font`, `.tarot-text`, `.result-box.tarot-result`.

**Запрос:** Шрифт не поменялся.

**Причина:** Битый `@font-face` в `style.css` с `{% static %}` (не работает в CSS-файле).

**Решение:** Удалить блок `@font-face` из CSS, использовать Google Fonts через `<link>` в `base.html`.

**Запрос:** Логика Таро и кубика согласно `TASK.md`.

**Решение:**
- Карта и результат броска появляются только после действия пользователя (кнопка).
- Таро: 1 карта в день (блокировка по `last_tarot_draw_at`).
- Кубик: повторные броски разрешены, но с паузой 10 секунд на фронтенде.
- Все элементы помечены как развлекательные.

**Запрос:** Ошибка `KeyError: 0` в `tarot_draw`.

**Причина:** `cards` — словарь `{"cards": [...]}`, а не список.

**Решение:** `cards = data["cards"]`, затем `random.choice(cards)`.

**Запрос:** `tarot_draw` — добавить сообщение `msg`, если карта уже выбрана или ошибка.

**Решение:** View возвращает `{"msg": "..."}` или `{"card": ..., "repeat": True}`. JS отображает соответствующий алерт.

**Запрос:** Ошибка `set: Illegal option -` в `entrypoint.sh`.

**Причина:** CRLF (Windows) переносы строк в shell-скрипте.

**Решение:** Пересохранить с LF (`sed -i 's/\r$//' entrypoint.sh` или PowerShell replace).

**Запрос:** Healthcheck `/health/` возвращает 400.

**Причина:** `DisallowedHost` — `localhost` не в `ALLOWED_HOSTS`, и/или нет маршрута `/health/`.

**Решение:** Добавить маршрут `/health/` и `localhost` в `ALLOWED_HOSTS`.

**Запрос:** `python manage.py createsuperuser` без ввода параметров.

**Решение:** Переменные окружения:
```bash
DJANGO_SUPERUSER_USERNAME=admin \
DJANGO_SUPERUSER_EMAIL=admin@example.com \
DJANGO_SUPERUSER_PASSWORD=StrongPassword123 \
python manage.py createsuperuser --noinput
```

**Запрос:** Статика 404 (`/static/css/style.css`).

**Причина:** Gunicorn не отдаёт статику, `collectstatic` не выполнен или `STATIC_ROOT` неверный.

**Решение:**
- Подключен `WhiteNoise` в `MIDDLEWARE`.
- `STATIC_ROOT = BASE_DIR / "staticfiles"`.
- `STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"`.
- `collectstatic` перенесён в `entrypoint.sh` (выполняется при старте контейнера, когда есть переменные окружения).
- Убран `collectstatic` из этапа сборки Dockerfile.

**Запрос:** `{% url %}` не работает в `.js` файлах.

**Причина:** Django-теги обрабатываются только в `.html` шаблонах.

**Решение:** Передавать URL из HTML в JS через `window.URLS = { ... }` или `data-атрибуты`.

**Запрос:** `{% static %}` не работает в JS.

**Решение:** Аналогично — передавать пути из HTML через `window.STATIC_URLS`.

**Запрос:** `Uncaught SyntaxError: Unexpected token '{'` в `main.js`.

**Причина:** Остались Django-теги `{% ... %}` в `.js` файле.

**Решение:** Удалить все `{% ... %}` из JS, использовать переменные `window.URLS` и `window.STATIC_URLS`.

**Запрос:** Как получить значения из `resp.json()`?

**Решение:** `const data = await resp.json();` — доступ через точку: `data.value`, `data.card.name`, `data.card.meaning`, `data.image_url`.

**Запрос:** Как создать span в JS?

**Решение:** `document.createElement('span')`, затем設置 `.className` и `.textContent` на отдельных строках (не цепочкой присваивания).

**Запрос:** Как подключить favicon?

**Решение:** Положить `favicon.ico` в `static/images/`, добавить `<link rel="icon" href="{% static 'images/favicon.ico' %}">` в `base.html`, выполнить `collectstatic`.


### 6. Модели Django

**Запрос:** Как через модель расширить стандартную таблицу `auth_user`?

**Решение (3 способа):**
1. **`OneToOneField` профиль** — для уже существующего проекта.
2. **Кастомная модель пользователя** (`AbstractUser` + `AUTH_USER_MODEL`) — для нового проекта.
3. **Прокси-модель** — только методы, без новых полей в БД.

**Запрос:** Проанализировать модели согласно заданию `docs/TASK.md`.

**Проблемы в исходных моделях:**
- `EntityBase` не нужен для всех сущностей.
- `PcUser` не расширяет `AbstractUser`, нет возраста/знака зодиака.
- `Interest` дублируется на каждого пользователя (нужен `ManyToMany` через справочник).
- `Habit` — заглушка.
- `User_Habit` и `Personal_Calendar` — запутанная структура.
- Отсутствуют модели новостей, обратной связи, параметров адаптации.

**Предложенная структура:**
- `PcUser(AbstractUser)` — `birth_date`, свойства `age`, `zodiac_sign`.
- `Interest` — справочник интересов.
- `UserInterest` — связь пользователь-интерес с весом.
- `Habit` — привычка пользователя.
- `HabitLog` — отметка выполнения на дату (`unique_together` habit+date).
- `NewsSource`, `NewsItem`, `UserNewsFeedback`, `NewsAdaptation`.

**Запрос:** Ошибки миграции `fields.E304` (clash reverse accessor).

**Решение:** Переопределить `groups` и `user_permissions` в `PcUser` с уникальными `related_name`:
```python
groups = models.ManyToManyField('auth.Group', related_name='pcuser_set', blank=True)
user_permissions = models.ManyToManyField('auth.Permission', related_name='pcuser_set', blank=True)
```

**Запрос:** Генерация методов `dice_roll` и `tarot_draw` в `views.py`.

**Решение:** Добавлены view с `@login_required`, возвращающие `JsonResponse`.

**Запрос:** Фон страниц неградиентным.

**Решение:** Заменён `linear-gradient` на `background-color: #f8f9fa`.


### 7. Тестирование (pytest)

**Запрос:** Настроить pytest для Django тестов.

**Решение:**
- Установлен `pytest-django`.
- Указан `DJANGO_SETTINGS_MODULE=pc_project.settings` в `pyproject.toml` или переменной окружения.
- Добавлен `PYTHONPATH` к папке с `pc_project`.
- Запуск из корня репозитория: `pytest personal_calendar/pc_app/tests/ -v`.

**Запрос:** Как передать `all_interests` в контекст при `GET` и ошибке `POST`?

**Решение:** Выполнить `all_interests = Interest.objects.all().order_by("name")` перед `if request.method`, добавить в оба вызова `render()`.

**Запрос:** Ошибка `ImproperlyConfigured: settings are not configured`.

**Решение:** Установить `pytest-django`, указать `django_settings_module` в `pyproject.toml` или переменную `DJANGO_SETTINGS_MODULE=pc_project.settings`, добавить `PYTHONPATH` к папке с `pc_project`.

**Запрос:** Ошибка `No module named 'pc_project'`.

**Причина:** `pythonpath` не указывает на папку, содержащую `pc_project`.

**Решение:** `pythonpath = ["personal_calendar"]` в `pyproject.toml`, запуск из корня репозитория.

**Запрос:** Тесты `test_profile_zodiak_sign` — параметры.

**Решение:** 24 параметра (начало и конец каждого знака), включая разделённый Козерог.

**Запрос:** Знак зодиака неверный (Козерог вместо Водолея/Стрельца).

**Причина:** Баг в условии `(m == sm and d >= sd) or (m == em and d <= ed)`.

**Решение:** Переписано на прямые сравнения кортежей `(месяц, день)` для каждого знака.

**Запрос:** Тесты `dice_roll` и `tarot_draw`.

**Решение:** Созданы `test_dice.py` и `test_tarot.py` с `@pytest.mark.django_db`, фикстурой `test_user`, проверками диапазона, повторного tirage, структуры карты.

**Запрос:** Фикстуры для Django тестов.

**Решение:** `conftest.py` с `test_user(db)`, `@pytest.mark.django_db` на тестах, `DJANGO_SETTINGS_MODULE` в `pyproject.toml` или переменной окружения.

**Запрос:** Ошибка `ImproperlyConfigured: settings are not configured` при запуске pytest.

**Решение:** Установить `pytest-django`, указать `django_settings_module` в `pyproject.toml` или переменную `DJANGO_SETTINGS_MODULE=pc_project.settings`, добавить `PYTHONPATH` к папке с `pc_project`.

**Запрос:** Ошибка `No module named 'pc_project'`.

**Причина:** `pythonpath` не указывает на папку, содержащую `pc_project`.

**Решение:** `pythonpath = ["personal_calendar"]` в `pyproject.toml`, запуск из корня репозитория.



### 8. Docker

**Запрос:** Проверить файлы для сборки Docker-образа, найти проблемы.

**Найденные проблемы:**
1. Несоответствие WSGI: `personal_calendar.pc_project.wsgi` (Dockerfile) vs `pc_project.wsgi` (compose).
2. Несоответствие учётных данных PostgreSQL (комpose без `POSTGRES_USER`/`POSTGRES_DB`, entrypoint ищет `user`/`pc_production`).
3. `collectstatic` на этапе сборки без переменных окружения.
4. Неверная команда проверки БД в entrypoint (`dbshell --command` не существует).
5. Жёсткий пароль `password` в compose.
6. `ALLOWED_HOSTS=*` / `0.0.0.0`.
7. Порт 5432 проброшен на хост.
8. Volumen `static_data` не смонтирован.
9. Контейнер от root.
10. Противоречие `UV_COMPILE_BYTECODE=1` и `PYTHONDONTWRITEBYTECODE=1`.

**Решение:** Исправленный `Dockerfile`, `docker-compose.yml`, `entrypoint.sh`, `.dockerignore`, `.env`.

**Проблема:** `role "user" does not exist` в PostgreSQL.

**Решение:** Добавить `POSTGRES_USER=user`, `POSTGRES_PASSWORD=password`, `POSTGRES_DB=pc_production` в compose.

**Проблема:** `set: Illegal option -` в `entrypoint.sh`.

**Решение:** CRLF → LF.

**Проблема:** Healthcheck `/health/` 400.

**Решение:** Добавить маршрут `/health/` и `localhost` в `ALLOWED_HOSTS`.

**Проблема:** Статика 404 в Docker.

**Решение:** `WhiteNoise`, `STATIC_ROOT`, `collectstatic` в entrypoint.

### 9. Новости и адаптация

**Запрос:** Новости с реальными источниками и персонализацией.

**Решение:**
- Модели `NewsSource` (RSS URL), `NewsItem` (заголовок, ссылка, источник, дата).
- Парсинг через `feedparser`.
- Персонализация: скорринг по совпадению с интересами пользователя.
- Отметки «интересно/не интересно» через `UserNewsFeedback`.
- Причина выбора показывается в блоке `news-reason`.
- Кнопка сброса адаптации (`NewsAdaptation.reset()`).
- Состояния: загрузка (spinner), ошибка (источник недоступен), пустой список.

### 10. JavaScript и шаблоны (последние исправления)

**Запрос:** Интересы не собираются в форму / не сохраняются.

**Причины:**
1. `initInterestTags()` не вызывался при открытии редактирования.
2. Логика сохранения интересов в `view_main.py` была закомментирована.
3. `all_interests` не передавался в контекст.

**Решение:**
- Добавлен вызов `initInterestTags()` в `toggleEditProfile(true)`.
- Раскомментирована логика: split по запятым, `get_or_create` для `Interest`, создание `UserInterest`.
- `all_interests` передаётся в контекст при `GET` и ошибке `POST`.

**Запрос:** При нажатии Enter данные отправляются на `/profile_edit/` вместо создания тега.

**Причина:** `<input>` внутри `<form>` — Enter вызывает сабмит формы.

**Решение:** `e.preventDefault()` в обработчике `keydown` на `Enter`, вызов `addInterest()`.

**Запрос:** `Not Found: /undefined` — ошибка автодополнения интересов.

**Причина:** `window.URLS.interests_autocomplete` был `undefined` (старые кэшированные шаблоны без `window.URLS`).

**Решение:** Обновить шаблон с `window.PROFILE_URLS`, очистить кэш браузера `Ctrl+F5`, проверить `urls.py` на наличие имени `interests_autocomplete`.

**Запрос:** Крестик для удаления тега интереса не отображается / не работает.

**Решение:**
- `initInterestTags()` вызывается при открытии редактирования (`toggleEditProfile(true)`).
- Кнопка удаления через `<i class="bi bi-x-circle-fill">` (не `<span>`).
- Флаги защиты от повторной инициализации слушателей (`tagsInited`, `interestsAutocompleteInited`).
- `renderTags()` перерисовывает теги и обновляет `#interestsHidden`.



### 11. Интеграция GigaChat

**Запрос:** Как сделать запрос к GigaChat на Python бесплатно?

**Решение:**
- Зарегистрироваться на [developers.sber.ru/plugins](https://developers.sber.ru/plugins).
- Создать приложение, получить `CLIENT_ID` и `CLIENT_SECRET`.
- Бесплатный тариф: ~100K токенов в день.
- OAuth-эндпоинт: `https://ngw.devices.sberbank.ru:9443/api/v2/oauth`.
- API-эндпоинт: `https://api.giga.chat/v1/chat/completions`.

**Запрос:** `requests.exceptions.SSLError: CERTIFICATE_VERIFY_FAILED`.

**Причина:** Sberbank использует self-signed сертификат для API.

**Решение:** Для разработки — `verify=False`. Для прода — скачать CA-сертификат:
```bash
echo | openssl s_client -connect ngw.devices.sberbank.ru:9443 2>/dev/null | openssl x509 > sber_ca.crt
echo | openssl s_client -connect api.giga.chat:443 2>/dev/null | openssl x509 > giga_chat_ca.crt
```

**Запрос:** `get_auth_header` возвращает tuple.

**Причина:** Запятая в конце строки `headers=settings.get_auth_header(),` создаёт кортеж.

**Решение:** Убрать запятую: `headers = settings.get_auth_header()`.

**Запрос:** `"Can't decode 'Authorization' header"`.

**Причина 1:** `AUTH_KEY` содержит готовый токен, а не `clientId:clientSecret`.

**Причина 2:** `CLIENT_SECRET` пустой — base64 декодируется в `clientId:` (с двоеточием).

**Решение:**
- В `config.py` добавить поля `CLIENT_ID` и `CLIENT_SECRET`.
- Кодировать credentials: `base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()`.
- Добавить `grant_type: client_credentials` в payload.
- Установить переменные окружения `GIGACHAT_CLIENT_ID` и `GIGACHAT_CLIENT_SECRET`.

**Запрос:** `httpx.ConnectError: certificate verify failed` при вызове `client.chat()`.

**Причина:** `gigachat` SDK использует `httpx` внутри, который не принимает параметр `verify`.

**Решение 1 (не сработало):** Патч `httpx.Client` через lambda — рекурсия.

**Решение 2 (не сработало):** `httpx.Client = lambda ...: _original(verify=False)` — конфликт с уже переданным `verify`.

**Решение 3 (сработало):** Использовать `requests` напрямую вместо SDK `gigachat`, обойти проблему SSL-верификации.

**Запрос:** `ConnectTimeoutError` к `giga.chat`.

**Причина:** Неправильный URL — `giga.chat` вместо `api.giga.chat`.

**Решение:** Правильный URL: `https://api.giga.chat/v1/chat/completions`.

**Запрос:** Как реализован запрос к GigaChat в проекте?

**Решение:** В `personal_calendar/pc_app/views/view_horoscope.py`:
- `_get_gigachat_token()` — делает POST на `settings.AUTH_URL` с Basic Auth (`CLIENT_ID:CLIENT_SECRET` в base64), `grant_type=client_credentials`, `scope=GIGACHAT_API_PERS`, возвращает `access_token`.
- `horoscope_today()` — делает POST на `settings.API_URL` с заголовком `Authorization: Bearer <token>`, JSON телом с `model="GigaChat-3-Ultra`, `messages` (system + user), `stream=False`.
- SSL-верификация через CA-сертификаты: `pc_app/data/sber_ca.crt` (OAuth) и `pc_app/data/giga_chat_ca.crt` (API).
- При ошибке `requests.exceptions.RequestException` возвращает `JsonResponse` с пустым `horoscope` и статус 500.

**Запрос:** Как замокать GigaChat в тестах на GitHub Actions?

**Решение:** Использовать `unittest.mock.patch` на `pc_app.views.view_horoscope.requests.post`:
- Первый вызов (токен) возвращает `{"access_token": "fake_token"}`.
- Второй вызов (чат) возвращает `{"choices": [{"message": {"content": "Тестовый гороскоп"}}]}`.
- Пример фикстуры `mock_gigachat` в `conftest.py`.

**Запрос:** Как определять, запущен ли тест на GitHub Actions workflows?

**Решение:** Проверить переменные окружения `CI=true` или `GITHUB_ACTIONS=true`:
```python
IS_CI = os.getenv("CI") == "true" or os.getenv("GITHUB_ACTIONS") == "true"
```
Если `IS_CI` — использовать моки, иначе — реальные вызовы (если есть ключи).

**Запрос:** Какие CA-сертификаты используются для GigaChat?

**Решение:**
- `pc_app/data/sber_ca.crt` — сертификат для `ngw.devices.sberbank.ru:9443` (OAuth).
- `pc_app/data/giga_chat_ca.crt` — сертификат для `api.giga.chat:443` (API chat).
- Получаются через `openssl s_client`:
```bash
echo | openssl s_client -connect ngw.devices.sberbank.ru:9443 2>/dev/null | openssl x509 > sber_ca.crt
echo | openssl s_client -connect api.giga.chat:443 2>/dev/null | openssl x509 > giga_chat_ca.crt
```
