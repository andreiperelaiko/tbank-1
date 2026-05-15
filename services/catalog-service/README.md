# Catalog Service

Демо-сервис маркетплейса: CRUD товаров и категорий. FastAPI + SQLAlchemy 2 (async) + PostgreSQL.

## Запуск

Из корня репозитория:

```bash
docker compose up --build
```

Поднимутся два контейнера:

- `catalog-postgres` — PostgreSQL 16 на порту `5433` (на хосте; внутри сети Docker — `5432`)
- `catalog-service` — FastAPI на порту `8000`

Ждать `service ... healthy`. Затем:

- Swagger: <http://localhost:8000/docs>
- Health: <http://localhost:8000/health>

## Примеры запросов

```bash
# 1. Создать категорию
curl -s -X POST http://localhost:8000/v1/categories \
  -H 'Content-Type: application/json' \
  -d '{"name": "Электроника", "slug": "electronics"}' | jq

# 2. Сохранить id категории из ответа
CATEGORY_ID=...

# 3. Список категорий
curl -s http://localhost:8000/v1/categories | jq

# 4. Создать товар (нужен X-Seller-Id — UUID продавца)
curl -s -X POST http://localhost:8000/v1/products \
  -H 'Content-Type: application/json' \
  -H 'X-Seller-Id: 11111111-1111-1111-1111-111111111111' \
  -d "{
        \"sku\": \"IPH-15-256\",
        \"title\": \"iPhone 15 256GB\",
        \"description\": \"Смартфон Apple\",
        \"price\": 89990.00,
        \"currency\": \"RUB\",
        \"stock\": 12,
        \"category_id\": \"$CATEGORY_ID\"
      }" | jq

# 5. Список товаров с поиском
curl -s "http://localhost:8000/v1/products?q=iphone&limit=10" | jq

# 6. Обновить товар (только владелец)
curl -s -X PATCH http://localhost:8000/v1/products/<PRODUCT_ID> \
  -H 'Content-Type: application/json' \
  -H 'X-Seller-Id: 11111111-1111-1111-1111-111111111111' \
  -d '{"price": 84990.00, "stock": 10}' | jq

# 7. Снять с продажи (soft delete)
curl -i -X DELETE http://localhost:8000/v1/products/<PRODUCT_ID> \
  -H 'X-Seller-Id: 11111111-1111-1111-1111-111111111111'
```

## Конфигурация (env)

| Переменная             | По умолчанию                                                | Описание                                  |
| ---------------------- | ----------------------------------------------------------- | ----------------------------------------- |
| `DATABASE_URL`         | `postgresql+asyncpg://catalog:catalog@localhost:5432/catalog` | DSN для asyncpg                           |
| `LOG_LEVEL`            | `INFO`                                                      | Уровень логирования                       |
| `AUTO_CREATE_SCHEMA`   | `true`                                                      | Создавать схему БД на старте (для демо)   |

## Что упрощено относительно прод-дизайна

См. [`docs/c4/component.md`](../../docs/c4/component.md) — секция в конце. Кратко:

- Аутентификация через заголовок `X-Seller-Id` вместо JWT.
- Поиск через `ILIKE` в Postgres.
- События в RabbitMQ не реализованы — только REST CRUD.
- Схема создаётся через `Base.metadata.create_all` вместо миграций.

Все эти упрощения сделаны, чтобы один контейнер с одним сервисом и Postgres демонстрировал работающий REST API.
