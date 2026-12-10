# Путь запроса

```mermaid
flowchart LR
 U[Браузер Tabler + fetch] -->|HTTPS| R[Render proxy]
 R --> G[Gunicorn]
 G --> W[WhiteNoise]
 W -->|/static/| F[staticfiles]
 W --> D[Django sessions + CSRF]
 D --> T[HTML templates]
 D --> A[DRF serializer + views]
 A --> O[Django ORM]
 O --> P[(PostgreSQL)]
```

На Windows вместо прокси и Gunicorn используется Waitress, вместо PostgreSQL — SQLite. Страницы /, /gear/, /history/ используют base.html и nav.html. На / отдельно подключена filters.html. Вход через /login/, регистрация через /signup/, выход POST /logout/. На запросы без сеанса DRF отвечает 403. Запросы к чужому номеру возвращают 404.

После каждой операции клиент перечитывает список и карточку. Поиск отложен на 220 мс. AbortController прерывает прежний запрос, epoch и version отбрасывают устаревшие ответы списка и карточки. Фильтры хранятся локально под ключом пользователя. При создании фильтры сбрасываются, чтобы новая строка была видна.
