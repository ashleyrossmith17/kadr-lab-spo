# Диагностика

| Симптом | Проверить | Действие |
|---|---|---|
| No module named django | python -m pip show Django | Запустить установку через интерпретатор .venv |
| DJANGO_SECRET_KEY не задан | Есть ли .env в корне | Выполнить python configure.py при первой установке, для существующего .env задать секрет вручную |
| /healthz/ возвращает 503 | python manage.py showmigrations | Проверить доступность БД и выполнить python manage.py migrate |
| Нет вариантов техники | /api/gear/ отвечает [] | python manage.py seed |
| Страница без оформления | /static/tabler.min.css возвращает 404 | python manage.py collectstatic --noinput и перезапуск |
| 400 Invalid HTTP_HOST | Сверить домен с ALLOWED_HOSTS | Добавить точное имя без https:// |
| 403 при PATCH | Вход, Origin и CSRF | Обновить страницу после входа, проверить доверенный источник и передачу X-CSRFToken |
| 404 для номера | Сравнить с личным списком | Проверить пользователя и факт удаления |
| 400 при резерве | Сравнить qty и free | Уменьшить количество, запросить резерв повторно |
| Render не видит PostgreSQL | Регион и состояние базы | Проверить внутреннее подключение в Environment, не печатать его в лог |
