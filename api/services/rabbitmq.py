"""
RabbitMQ service for publishing tasks to the message queue.

Publishes JSON task messages that workers consume independently.
Each task contains the trip ID and task type so the right worker
can pick it up.
"""

import json
import os
import pika


def get_connection():
    """Create a RabbitMQ connection using environment variables."""
    credentials = pika.PlainCredentials(
        os.getenv("RABBITMQ_USER", "guest"),
        os.getenv("RABBITMQ_PASSWORD", "guest"),
    )
    parameters = pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "localhost"),
        port=int(os.getenv("RABBITMQ_PORT", 5672)),
        credentials=credentials,
    )
    return pika.BlockingConnection(parameters)


def publish_task(trip_id, task_type):
    """
    Publish a task message to RabbitMQ.

    The message is JSON containing trip_id and task_type.
    Workers listen to queues named after their task type
    (e.g., 'transportation_tasks', 'hotel_tasks').
    """
    connection = get_connection()
    try:
        channel = connection.channel()

        # Declare the queue for this task type (durable = survives broker restart)
        queue_name = f"{task_type}_tasks"
        channel.queue_declare(queue=queue_name, durable=True)

        # Build the task message
        message = {
            "trip_id": trip_id,
            "task_type": task_type,
        }

        # Publish with delivery_mode=2 so the message survives broker restart
        channel.basic_publish(
            exchange="",
            routing_key=queue_name,
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2),
        )
    finally:
        connection.close()


def publish_all_tasks(trip_id):
    """Publish one task for each of the four worker types."""
    task_types = ["transportation", "hotel", "restaurant", "attraction"]
    for task_type in task_types:
        publish_task(trip_id, task_type)
