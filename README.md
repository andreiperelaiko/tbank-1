# Marketplace — SOA / Microservices Architecture

Учебный проект: проектирование архитектуры цифрового маркетплейса (продавцы публикуют товары, покупатели оформляют заказы).

## Что внутри

- [`docs/architecture.md`](docs/architecture.md) — архитектурные решения и аргументация.
- [`docs/c4/context.md`](docs/c4/context.md) — C4 уровень 1: System Context.
- [`docs/c4/container.md`](docs/c4/container.md) — C4 уровень 2: Containers.
- [`docs/c4/component.md`](docs/c4/component.md) — C4 уровень 3: Components (Catalog Service).
- [`services/catalog-service/`](services/catalog-service) — Catalog Service на FastAPI + PostgreSQL.
- [`docker-compose.yml`](docker-compose.yml) — Catalog Service + Postgres.

## Покрытые требования

| Требование из ТЗ | Где реализовано |
| ---------------- | --------------- |
| Персонализированная лента | `Feed Service` + Redis |
| Каталог для продавцов | `Catalog Service` в Docker |
| Пользователи | `User Service` |
| Оформление заказов | `Order Service` |
| Платежи | `Payment Service` + внешний PSP |
| Уведомления | `Notification Service` + RabbitMQ |
| C4-диаграммы | `docs/c4/*` |
| Один сервис в Docker | `services/catalog-service` |
| Архитектурные решения | `docs/architecture.md` |

## Быстрый старт

```bash
docker compose up --build
```

- Swagger: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

Примеры запросов — в [`services/catalog-service/README.md`](services/catalog-service/README.md).
