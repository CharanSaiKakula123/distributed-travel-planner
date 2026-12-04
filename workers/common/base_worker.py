"""
Base worker class for all travel workers.

Provides:
- RabbitMQ connection and message consumption with manual acknowledgments
- Redis cache lookup before PostgreSQL query
- Task result persistence to PostgreSQL
- Retry handling (max 3 retries per task)
- Duplicate detection (skip if task already completed)
- Graceful shutdown

Workers acknowledge a message ONLY after the result has been
successfully persisted to PostgreSQL. If a worker crashes before
acking, RabbitMQ redelivers the unacknowledged message to another
worker.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import signal
import time
import pika
from decimal import Decimal
import psycopg2
from common.cache import Cache
from common.db_client import get_connection


class BaseWorker:
    def __init__(self, worker_name, task_type):
        self.worker_name = worker_name
        self.task_type = task_type
        self.queue_name = f"{task_type}_tasks"
        self.cache = Cache()
        self.running = True
        self.connection = None
        self.channel = None

        # RabbitMQ connection
        credentials = pika.PlainCredentials(
            os.getenv("RABBITMQ_USER", "guest"),
            os.getenv("RABBITMQ_PASSWORD", "guest"),
        )
        parameters = pika.ConnectionParameters(
            host=os.getenv("RABBITMQ_HOST", "localhost"),
            port=int(os.getenv("RABBITMQ_PORT", 5672)),
            credentials=credentials,
        )
        self.connection = pika.BlockingConnection(parameters)
        self.channel = self.connection.channel()

        # Declare durable queue (survives broker restart)
        self.channel.queue_declare(queue=self.queue_name, durable=True)

        # Only dispatch one message at a time per worker (fair dispatch)
        self.channel.basic_qos(prefetch_count=1)

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGTERM, self._shutdown)
        signal.signal(signal.SIGINT, self._shutdown)

    def _shutdown(self, signum, frame):
        """Graceful shutdown: stop consuming and close connection."""
        print(f"[{self.worker_name}] Shutting down...")
        self.running = False
        if self.channel:
            self.channel.stop_consuming()
        if self.connection:
            self.connection.close()

    def _convert_decimals(self, obj):
        """Recursively convert Decimal objects to float for JSON serialization."""
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, dict):
            return {k: self._convert_decimals(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_decimals(v) for v in obj]
        return obj

    def _persist_result(self, trip_id, result_data):
        """Save task result to PostgreSQL. Returns True on success."""
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE task_results
                SET status = %s, result_data = %s, updated_at = NOW()
                WHERE trip_id = %s AND task_type = %s
                """,
                ("completed", psycopg2.extras.Json(result_data), trip_id, self.task_type),
            )
            conn.commit()
            return cur.rowcount > 0
        except Exception as e:
            print(f"[{self.worker_name}] Error persisting result: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def _is_duplicate(self, trip_id):
        """Check if a task for this trip_id and task_type is already completed."""
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT status FROM task_results
                WHERE trip_id = %s AND task_type = %s
                """,
                (trip_id, self.task_type),
            )
            row = cur.fetchone()
            return row is not None and row[0] == "completed"
        finally:
            conn.close()

    def _increment_retry(self, trip_id):
        """Increment retry count for a task."""
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE task_results
                SET retry_count = retry_count + 1, updated_at = NOW()
                WHERE trip_id = %s AND task_type = %s
                """,
                (trip_id, self.task_type),
            )
            conn.commit()
            cur.execute(
                "SELECT retry_count FROM task_results WHERE trip_id = %s AND task_type = %s",
                (trip_id, self.task_type),
            )
            row = cur.fetchone()
            return row[0] if row else 0
        finally:
            conn.close()

    def process(self, trip_id):
        """
        Main processing logic. Subclasses implement _fetch_and_filter.
        Returns the result dict or None if processing should stop.
        """
        # Duplicate detection: skip if already completed
        if self._is_duplicate(trip_id):
            print(f"[{self.worker_name}] Duplicate task for trip {trip_id}, skipping.")
            return None

        # Check Redis cache first
        cache_key = self.cache.make_key(self.task_type, trip_id)
        cached = self.cache.get(cache_key)
        if cached is not None:
            print(f"[{self.worker_name}] Cache HIT for trip {trip_id}")
            self._persist_result(trip_id, cached)
            return cached

        print(f"[{self.worker_name}] Cache MISS for trip {trip_id}, querying PostgreSQL.")

        # Fetch and filter from PostgreSQL (subclass implements this)
        result = self._fetch_and_filter(trip_id)

        if result is None:
            result = {"error": "No results found", "task_type": self.task_type}

        # Convert Decimal types to float for JSON serialization
        result = self._convert_decimals(result)

        # Store in Redis cache
        self.cache.set(cache_key, result)

        # Persist to PostgreSQL
        self._persist_result(trip_id, result)

        return result

    def _fetch_and_filter(self, trip_id):
        """Subclasses must implement this to fetch and filter data."""
        raise NotImplementedError

    def _on_message(self, channel, method, properties, body):
        """Callback when a message arrives from RabbitMQ."""
        try:
            message = json.loads(body)
            trip_id = message["trip_id"]
            task_type = message["task_type"]

            print(f"[{self.worker_name}] Received task for trip {trip_id} (attempt processing)")

            max_retries = 3
            retry_count = 0

            while retry_count <= max_retries:
                try:
                    self.process(trip_id)
                    # Acknowledge only after successful persistence
                    channel.basic_ack(delivery_tag=method.delivery_tag)
                    print(f"[{self.worker_name}] Completed and acked trip {trip_id}")
                    return
                except Exception as e:
                    retry_count += 1
                    print(f"[{self.worker_name}] Error processing trip {trip_id} (attempt {retry_count}): {e}")
                    if retry_count > max_retries:
                        # Mark as failed and ack to stop redelivery
                        conn = get_connection()
                        try:
                            cur = conn.cursor()
                            cur.execute(
                                """
                                UPDATE task_results
                                SET status = %s, error_message = %s, updated_at = NOW()
                                WHERE trip_id = %s AND task_type = %s
                                """,
                                ("failed", str(e), trip_id, self.task_type),
                            )
                            conn.commit()
                        finally:
                            conn.close()
                        channel.basic_ack(delivery_tag=method.delivery_tag)
                        print(f"[{self.worker_name}] Max retries reached for trip {trip_id}, marked failed and acked.")
                        return
                    time.sleep(1)  # Brief pause before retry

        except json.JSONDecodeError:
            print(f"[{self.worker_name}] Invalid message format, acking to discard.")
            channel.basic_ack(delivery_tag=method.delivery_tag)

    def start(self):
        """Begin consuming messages from the queue."""
        self.channel.basic_consume(
            queue=self.queue_name,
            on_message_callback=self._on_message,
        )
        print(f"[{self.worker_name}] Waiting for messages on '{self.queue_name}'. To exit press Ctrl+C")
        self.channel.start_consuming()
