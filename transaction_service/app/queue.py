import json
import logging
import pika
from app.config import settings

logger = logging.getLogger("transaction_service")


def publish_transaction_event(account_id: int, amount: float, tx_type: str):
    """Publish a transaction event to RabbitMQ for the account service."""
    try:
        connection = pika.BlockingConnection(pika.URLParameters(settings.RABBITMQ_URL))
        channel = connection.channel()
        channel.queue_declare(queue="transaction_queue", durable=True)
        message = json.dumps({
            "account_id": account_id,
            "amount": amount,
            "type": tx_type,
        })
        channel.basic_publish(
            exchange="",
            routing_key="transaction_queue",
            body=message,
            properties=pika.BasicProperties(delivery_mode=2),
        )
        connection.close()
        logger.info("Published transaction event", extra={
            "account_id": account_id, "amount": amount, "type": tx_type,
        })
    except Exception as e:
        logger.error("Failed to publish event", extra={"error": str(e)})
