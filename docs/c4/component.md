# C4 — Уровень 3. Components (Catalog Service)

Внутреннее устройство Catalog Service — сервиса, поднятого в Docker.

```mermaid
flowchart TB
    gw["API Gateway"]
    pg[("PostgreSQL")]

    subgraph svc["Catalog Service"]
        api["REST API<br/>/products, /categories, /health"]
        auth["Проверка продавца"]
        service["Сценарии каталога"]
        repo["Доступ к БД"]
    end

    gw --> api
    api --> auth
    auth --> service
    service --> repo
    repo --> pg
```

## Компоненты

| Компонент | Ответственность |
| --------- | --------------- |
| REST API | HTTP-эндпоинты и валидация входных данных |
| Проверка продавца | Определяет `seller_id` и права на изменение товара |
| Сценарии каталога | Создание, обновление, список и поиск товаров |
| Доступ к БД | Чтение и запись в PostgreSQL |

## Эндпоинты демо-сервиса

| Метод | Путь | Описание |
| ----- | ---- | -------- |
| GET | `/health` | Проверка готовности |
| GET | `/v1/products` | Список товаров |
| GET | `/v1/products/{id}` | Карточка товара |
| POST | `/v1/products` | Создать товар |
| PATCH | `/v1/products/{id}` | Обновить товар |
| DELETE | `/v1/products/{id}` | Снять с продажи |
| GET | `/v1/categories` | Список категорий |

В Docker для простоты продавец передаётся заголовком `X-Seller-Id`, поиск — через PostgreSQL.
