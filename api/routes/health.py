"""
Health route: GET /health

Checks that PostgreSQL, RabbitMQ, and Redis are all reachable.
Returns overall status and per-service status.
"""

from fastapi import APIRouter
from api.services import db, rabbitmq
import redis
import os

router = APIRouter()


def check_postgres():
    try:
        conn = db.get_connection()
        conn.close()
        return "healthy"
    except Exception as e:
        return f"unhealthy: {str(e)}"


def check_rabbitmq():
    try:
        conn = rabbitmq.get_connection()
        conn.close()
        return "healthy"
    except Exception as e:
        return f"unhealthy: {str(e)}"


def check_redis():
    try:
        r = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", 6379)),
        )
        r.ping()
        return "healthy"
    except Exception as e:
        return f"unhealthy: {str(e)}"


@router.get("/health")
def health():
    services = {
        "postgres": check_postgres(),
        "rabbitmq": check_rabbitmq(),
        "redis": check_redis(),
    }
    overall = "healthy" if all(v == "healthy" for v in services.values()) else "degraded"
    return {"status": overall, "services": services}
