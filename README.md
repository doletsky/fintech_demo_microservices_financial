# Microservices Financial System

Microservices architecture for financial accounting: **Service A** (Django/DRF) — account management, **Service B** (FastAPI) — transaction processing. Communication via **RabbitMQ**, PayPal mock service, full observability stack.

## Architecture

```
┌──────────────┐     RabbitMQ      ┌──────────────────┐
│  Service A   │◄───────────────►│   Service B      │
│  (Django)    │  transaction_queue │   (FastAPI)     │
│  Accounts    │                   │   Transactions  │
│  PostgreSQL  │                   │   MySQL         │
└──────────────┘                   │   + Mock PayPal │
                                   └──────────────────┘
```

## Features

- Service A: CRUD accounts, balance management, async update via queue
- Service B: idempotent transactions, deduplication, PayPal mock
- RabbitMQ for async message exchange (transaction_queue)
- Component isolation, logging, recovery
- Structured JSON logging in both services
- Loki + Promtail + Grafana with labels (service, transaction_id, payment_status)
- PostgreSQL for accounts, MySQL for transactions

## Stack

| Component      | Technology                |
|---------------|---------------------------|
| Service A     | Django 5.x + DRF          |
| Service B     | FastAPI (async)           |
| Queue         | RabbitMQ                  |
| Accounts DB   | PostgreSQL                |
| Transactions DB | MySQL                   |
| Logging       | Loki + Promtail + Grafana |
| Container     | Docker + docker-compose   |
