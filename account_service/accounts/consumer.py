"""RabbitMQ consumer that listens for transaction events and updates account balances."""
import json
import logging
import os
import threading
import time

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

import pika
from django.conf import settings
from accounts.models import Account

logger = logging.getLogger("accounts")


def process_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        account_id = data.get("account_id")
        amount = float(data.get("amount", 0))
        tx_type = data.get("type", "deposit")

        account = Account.objects.get(id=account_id)
        if tx_type == "deposit":
            account.balance += amount
        elif tx_type in ("withdrawal", "payment"):
            account.balance -= amount
        account.save()

        logger.info(
            "Balance updated via queue",
            extra={"account_id": account_id, "amount": amount, "type": tx_type, "new_balance": str(account.balance)},
        )
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        logger.error("Error processing message", extra={"error": str(e)})
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


def start_consumer():
    while True:
        try:
            connection = pika.BlockingConnection(
                pika.URLParameters(settings.RABBITMQ_URL)
            )
            channel = connection.channel()
            channel.queue_declare(queue="transaction_queue", durable=True)
            channel.basic_consume(queue="transaction_queue", on_message_callback=process_message)
            logger.info("Started consuming from transaction_queue")
            channel.start_consuming()
        except Exception as e:
            logger.error("Consumer connection error, retrying...", extra={"error": str(e)})
            time.sleep(5)


if __name__ == "__main__":
    start_consumer()
