# C4 — Уровень 2. Containers

Внутреннее устройство платформы: сервисы, хранилища и обмен событиями.

```mermaid
flowchart LR
    buyer["Покупатель"]
    seller["Продавец"]
    psp["PSP"]

    gw["API Gateway"]

    user["User Service"]
    catalog["Catalog Service<br/>в Docker"]
    feed["Feed Service"]
    order["Order Service"]
    payment["Payment Service"]
    notify["Notification Service"]

    pg[("PostgreSQL")]
    redis[("Redis")]
    mq{{"RabbitMQ"}}

    buyer --> gw
    seller --> gw
    gw --> user
    gw --> catalog
    gw --> feed
    gw --> order

    user --> pg
    catalog --> pg
    order --> pg
    payment --> pg
    feed --> redis
    feed --> catalog

    order --> catalog
    order --> payment
    payment --> psp

    order --> mq
    catalog --> mq
    mq --> notify
    mq --> feed
```

## Контейнеры

| Контейнер | Зачем |
| --------- | ----- |
| API Gateway | Единая точка входа, TLS, проверка JWT, маршрутизация |
| User Service | Регистрация, вход, роли `buyer` / `seller`, профили |
| Catalog Service | Товары, категории, остатки. Поднят в Docker для демо |
| Feed Service | Персональная лента: история просмотров + популярное в категории |
| Order Service | Корзина, создание заказа, смена статусов |
| Payment Service | Списание через PSP, учёт платежей и комиссии |
| Notification Service | Письма и push по событиям заказа |
| PostgreSQL | Отдельная схема на сервис |
| Redis | Кэш ленты и короткоживущие данные |
| RabbitMQ | Асинхронные события между сервисами |

## Ключевые потоки

### Оформление заказа

```mermaid
sequenceDiagram
    actor B as Покупатель
    participant GW as API Gateway
    participant O as Order Service
    participant C as Catalog Service
    participant P as Payment Service
    participant MQ as RabbitMQ
    participant N as Notification

    B->>GW: POST /orders
    GW->>O: create order
    O->>C: reserve stock
    C-->>O: ok
    O->>P: charge
    P-->>O: ok
    O->>MQ: OrderPaid
    MQ->>N: OrderPaid
    N->>B: уведомление
    O-->>B: заказ создан
```

### Обновление каталога и ленты

```mermaid
sequenceDiagram
    actor S as Продавец
    participant GW as API Gateway
    participant C as Catalog Service
    participant MQ as RabbitMQ
    participant F as Feed Service

    S->>GW: PUT /products/{id}
    GW->>C: update product
    C->>MQ: ProductUpdated
    MQ->>F: ProductUpdated
    F->>F: обновить кэш ленты
```
