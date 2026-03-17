# Launch and Testing

## Requirements

- Docker and Docker Compose

## Quick Start

```bash
cd 03_microservices_financial
cp .env.example .env
docker compose up --build -d
```

## Available Services

| Service         | URL                              |
|-----------------|----------------------------------|
| Service A (accounts) | http://localhost:8001/api/  |
| Service B (transactions) | http://localhost:8002/docs |
| RabbitMQ Management | http://localhost:15672 (guest/guest) |
| Grafana         | http://localhost:3000 (admin/admin) |

## Example Requests

### Create Account (Service A)
```bash
curl -X POST http://localhost:8001/api/accounts/ \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "balance": "1000.00"}'
```

### Create Transaction (Service B)
```bash
curl -X POST http://localhost:8002/api/transactions \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: tx-001" \
  -d '{"account_id": 1, "amount": 150.00, "type": "withdrawal"}'
```

### Pay via PayPal (Service B)
```bash
curl -X POST http://localhost:8002/payments/paypal/create \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'
```

## Tests

```bash
# Service A tests
docker compose run --rm account_service python manage.py test

# Service B tests
docker compose run --rm transaction_service pytest tests/ -v
```

## Logs in Grafana

- Explore → Loki → `{service="account"}` or `{service="transaction"}`
