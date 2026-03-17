# Запуск и тестирование

## Требования

- Docker и Docker Compose

## Быстрый запуск

```bash
cd 03_microservices_financial
cp .env.example .env
docker compose up --build -d
```

## Доступные сервисы

| Сервис | URL |
|--------|-----|
| Сервис A (аккаунты) | http://localhost:8001/api/ |
| Сервис B (транзакции) | http://localhost:8002/docs |
| RabbitMQ Management | http://localhost:15672 (guest/guest) |
| Grafana | http://localhost:3000 (admin/admin) |

## Примеры запросов

### Создать аккаунт (Сервис A)
```bash
curl -X POST http://localhost:8001/api/accounts/ \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "balance": "1000.00"}'
```

### Создать транзакцию (Сервис B)
```bash
curl -X POST http://localhost:8002/api/transactions \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: tx-001" \
  -d '{"account_id": 1, "amount": 150.00, "type": "withdrawal"}'
```

### Оплата через PayPal (Сервис B)
```bash
curl -X POST http://localhost:8002/payments/paypal/create \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'
```

## Тесты

```bash
# Тесты сервиса A
docker compose run --rm account_service python manage.py test

# Тесты сервиса B
docker compose run --rm transaction_service pytest tests/ -v
```

## Логи в Grafana

- Explore → Loki → `{service="account"}` или `{service="transaction"}`
- Фильтры: transaction_id, payment_status, level

## Остановка

```bash
docker compose down -v
```
