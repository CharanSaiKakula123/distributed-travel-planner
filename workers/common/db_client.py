"""
Shared read-only database client for workers.

Provides query functions that workers use to fetch transportation,
hotel, restaurant, and attraction data from PostgreSQL.
"""

import os
import psycopg2
import psycopg2.extras


def get_connection():
    """Create a PostgreSQL connection using environment variables."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", 5432)),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        dbname=os.getenv("POSTGRES_DB", "travel_planner"),
    )


def get_transportation(city, origin):
    """Fetch transportation options from origin to the destination city."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(
            """
            SELECT origin, destination, mode, price, duration_hours
            FROM transportation
            WHERE city = %s AND origin = %s
            ORDER BY price ASC
            """,
            (city, origin),
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_hotels(city, max_price_per_night):
    """Fetch hotels in a city under a max price per night."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(
            """
            SELECT name, price_per_night, rating, type
            FROM hotels
            WHERE city = %s AND price_per_night <= %s
            ORDER BY rating DESC
            """,
            (city, max_price_per_night),
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_restaurants(city, max_cost, preferred_cuisines=None):
    """Fetch restaurants in a city under a max cost, optionally filtering by cuisine."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        if preferred_cuisines:
            placeholders = ",".join(["%s"] * len(preferred_cuisines))
            cur.execute(
                f"""
                SELECT name, cuisine, price_level, rating, estimated_cost
                FROM restaurants
                WHERE city = %s AND estimated_cost <= %s AND cuisine IN ({placeholders})
                ORDER BY rating DESC
                """,
                [city, max_cost] + preferred_cuisines,
            )
        else:
            cur.execute(
                """
                SELECT name, cuisine, price_level, rating, estimated_cost
                FROM restaurants
                WHERE city = %s AND estimated_cost <= %s
                ORDER BY rating DESC
                """,
                (city, max_cost),
            )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_attractions(city, max_entry_cost, preferred_categories=None):
    """Fetch attractions in a city under a max entry cost, optionally filtering by category."""
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        if preferred_categories:
            placeholders = ",".join(["%s"] * len(preferred_categories))
            cur.execute(
                f"""
                SELECT name, category, entry_cost, rating, duration_hours
                FROM attractions
                WHERE city = %s AND entry_cost <= %s AND category IN ({placeholders})
                ORDER BY rating DESC
                """,
                [city, max_entry_cost] + preferred_categories,
            )
        else:
            cur.execute(
                """
                SELECT name, category, entry_cost, rating, duration_hours
                FROM attractions
                WHERE city = %s AND entry_cost <= %s
                ORDER BY rating DESC
                """,
                (city, max_entry_cost),
            )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()
