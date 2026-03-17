# How the Project Works

## General Idea

This project is an example of a microservices architecture for financial accounting. Instead of one big application, there are two separate services, each responsible for its own part. They communicate with each other via a message queue.

## Two Services

### Service A — Accounts (Django)
Responsible for storing account information: owner's name, current balance. When a message about a completed transaction comes from Service B, Service A updates the account balance.

### Service B — Transactions (FastAPI)
Handles financial operations: deposits, withdrawals, payments. Each transaction is checked for uniqueness (to avoid duplicates). The PayPal mock for simulating online payments also lives here.

## How They Communicate

Services do not call each other directly. Instead, **RabbitMQ** is used—a message broker (like a mailbox between services).

When Service B completes a transaction, it puts a message in the `transaction_queue`. Service A listens to this queue and, upon receiving a message, updates the account balance.

This approach provides:
- **Isolation** — if one service goes down, the other keeps working
- **Scalability** — you can run multiple instances of each service
- **Reliability** — messages are not lost, even if the receiver is temporarily unavailable

## PayPal Mock

Service B simulates payment via PayPal:
1. User clicks "Pay with PayPal"
2. Payment is created (create)
3. PayPal "confirms" the payment (capture)
4. Webhook notifies the system → transaction status is updated → message to queue → balance updated in Service A

## Different Databases

Each service has its own database:
- Service A uses **PostgreSQL** (reliable, good for financial data)
- Service B uses **MySQL** (widely used, fast for transactional data)

This is a typical microservices pattern—each service owns its data.

## Logging

Both services write structured JSON logs. Promtail collects logs from all containers, sends them to Loki, and Grafana allows searching and visualization. Labels help filter: `service=account` or `service=transaction`.

## Data Flow

```
User → Service B (create transaction)
                    ↓
              Idempotency check
                    ↓
              Save to MySQL
                    ↓
              (optional) Mock PayPal → webhook → status update
                    ↓
              Message to RabbitMQ (transaction_queue)
                    ↓
              Service A: receives message → updates balance in PostgreSQL
                    ↓
```
