"""
Database service for the FastAPI backend.

Handles all PostgreSQL operations: inserting trip requests,
updating status, fetching trip data, and storing task results.
"""

import os
import psycopg2
import psycopg2.extras


def get_connection():
    """Create a new PostgreSQL connection using environment variables."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", 5432)),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        dbname=os.getenv("POSTGRES_DB", "travel_planner"),
    )


def create_trip(trip_id, destination, origin, num_days, num_travelers, budget, preferences):
    """Insert a new trip request into the trips table with 'pending' status."""
    import json
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO trips (id, destination, origin, num_days, num_travelers, budget, preferences, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (trip_id, destination, origin, num_days, num_travelers, budget, json.dumps(preferences), "pending"),
        )
        conn.commit()
    finally:
        conn.close()


def get_trip(trip_id):
    """Fetch a trip record by ID. Returns a dict or None if not found."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM trips WHERE id = %s", (trip_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_trip_status(trip_id, status):
    """Update the status of a trip (e.g., 'pending' -> 'completed' or 'failed')."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE trips SET status = %s, updated_at = NOW() WHERE id = %s",
            (status, trip_id),
        )
        conn.commit()
    finally:
        conn.close()


def create_task_result(trip_id, task_type):
    """Create a pending task_result record for a worker to fill in."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO task_results (trip_id, task_type, status)
            VALUES (%s, %s, %s)
            ON CONFLICT (trip_id, task_type) DO NOTHING
            """,
            (trip_id, task_type, "pending"),
        )
        conn.commit()
    finally:
        conn.close()


def update_task_result(trip_id, task_type, result_data, status="completed"):
    """Persist a worker's result and mark the task as completed."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE task_results
            SET status = %s, result_data = %s, updated_at = NOW()
            WHERE trip_id = %s AND task_type = %s
            """,
            (status, psycopg2.extras.Json(result_data), trip_id, task_type),
        )
        conn.commit()
    finally:
        conn.close()


def get_task_results(trip_id):
    """Fetch all task results for a trip. Returns a dict keyed by task_type."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(
            "SELECT task_type, status, result_data FROM task_results WHERE trip_id = %s",
            (trip_id,),
        )
        rows = cur.fetchall()
        return {row["task_type"]: dict(row) for row in rows}
    finally:
        conn.close()


def get_all_task_statuses(trip_id):
    """Fetch status of all task results for a trip."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(
            "SELECT task_type, status FROM task_results WHERE trip_id = %s",
            (trip_id,),
        )
        rows = cur.fetchall()
        return {row["task_type"]: row["status"] for row in rows}
    finally:
        conn.close()


def create_itinerary(trip_id, day_by_day, estimated_total_cost):
    """Insert the final aggregated itinerary."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO itineraries (trip_id, day_by_day, estimated_total_cost)
            VALUES (%s, %s, %s)
            ON CONFLICT (trip_id) DO UPDATE
            SET day_by_day = EXCLUDED.day_by_day,
                estimated_total_cost = EXCLUDED.estimated_total_cost
            """,
            (trip_id, psycopg2.extras.Json(day_by_day), estimated_total_cost),
        )
        conn.commit()
    finally:
        conn.close()


def get_itinerary(trip_id):
    """Fetch the itinerary for a trip. Returns a dict or None."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT day_by_day, estimated_total_cost FROM itineraries WHERE trip_id = %s", (trip_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()
