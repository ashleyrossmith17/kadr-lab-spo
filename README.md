# Кадр · прокат техники для студенческих съёмок

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/ashleyrossmith17/kadr-lab-spo)

Оператор выбирает камеру, свет, микрофон или опору. Черновик не занимает технику. При резерве сервер проверяет остаток, при возврате восстанавливает его. У каждого пользователя свой список и журнал. Каталог общий. Учебный стенд предназначен для вымышленных данных.

## Быстрый старт

Нужны Git, Python 3.14 с pip, интернет для первой установки и современный браузер. Команды для PowerShell из пустой папки.

```powershell
git clone https://github.com/ashleyrossmith17/kadr-lab-spo.git
cd kadr-lab-spo
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python configure.py
.venv/Scripts/python manage.py migrate
.venv/Scripts/python manage.py seed
.venv/Scripts/python manage.py collectstatic --noinput
.venv/Scripts/python manage.py test
.venv/Scripts/python -m waitress --listen=127.0.0.1:8000 studio.wsgi:application
```

В Linux вместо .venv/Scripts/python используйте .venv/bin/python. Проверка http://127.0.0.1:8000/healthz/ возвращает {"status":"ok"}. Откройте http://127.0.0.1:8000/signup/, зарегистрируйтесь и войдите. Создайте заявку «Интервью» на две Sony A6400. В чистой базе после резерва останется 1 из 3. Запомните номер, остановите сервер Ctrl+C, повторите последнюю команду, войдите и проверьте тот же номер. Верните технику. Для повторения проверки в отдельном процессе используйте python verify.py из созданного окружения при остановленном сервере. Скрипт создаёт отдельную локальную базу во временном каталоге.

## Устройство

Django и DRF обрабатывают данные, Tabler 1.8.2 и обычный JavaScript отвечают за интерфейс. Локально работают SQLite и Waitress, на Render предусмотрены PostgreSQL и Gunicorn.
- studio/settings.py — окружение, безопасность и база. studio/urls.py — маршруты. studio/wsgi.py — точка запуска.
- rental/models.py — таблицы, rental/migrations — схема. rental/management/commands/seed.py добавляет отсутствующую технику, не меняя текущие остатки.
- rental/serializers.py проверяет поля. rental/views.py проверяет владельца и выполняет транзакции. rental/tests.py содержит серверные проверки.
- rental/templates — страницы и включаемые фрагменты. rental/static — Tabler, стили и desk.js. staticfiles создаётся при сборке.
- configure.py формирует .env из .env.example со случайным ключом. requirements.txt фиксирует версии. render.yaml описывает бесплатные ресурсы. Не публикуйте .env, файлы БД и данные авторизации.
- [Архитектура](docs/architecture.md) · [Модели](docs/database.md) · [API](docs/api.md) · [Развёртывание](docs/deployment.md) · [Диагностика](docs/troubleshooting.md).

Tabler распространяется по [лицензии MIT](https://github.com/tabler/tabler/blob/main/LICENSE).
