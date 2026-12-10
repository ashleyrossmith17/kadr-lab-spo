# Данные

```mermaid
erDiagram
 USER ||--o{ BOOKING : owner
 USER ||--o{ EVENT : actor
 CATEGORY ||--o{ GEAR : category
 GEAR ||--o{ BOOKING : gear
 BOOKING o|--o{ EVENT : booking
```

У всех таблиц есть первичный ключ id. User — стандартный пользователь Django. Category.name и Gear.name уникальны. Gear.category_id указывает на тип, total и free — общий и доступный запас. Booking хранит owner_id, gear_id, title, note, qty, status, created. Event хранит booking_id, number, actor_id, action, at. После удаления booking_id становится NULL, исходный номер сохраняется.

| Из | В | Остаток |
|---|---|---|
| new | held | free − qty, только если хватает |
| held | done | free + qty |
| done | — | повторный возврат запрещён |

Прямой переход new → done отклоняется. Удаление held запрещено. Заметку можно изменить всегда. Объект выбирается по владельцу до обработки входа. В PostgreSQL select_for_update блокирует строки заявки и оборудования, на SQLite включён IMMEDIATE. Внутри atomic обновляются остаток, статус и событие. test_rollback вызывает исключение до записи события и проверяет исходное состояние.
