"""
Seed script: loads the curated travel dataset into PostgreSQL.
Reads travel_data.json and inserts records into the database tables.
"""

import json
import os
import psycopg2


def get_connection():
    """Connect to PostgreSQL using environment variables."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", 5432)),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        dbname=os.getenv("POSTGRES_DB", "travel_planner"),
    )


def load_dataset(path):
    """Load the curated travel dataset from a JSON file."""
    with open(path, "r") as f:
        return json.load(f)


def seed_database(conn, dataset):
    """Insert transportation, hotel, restaurant, and attraction records."""
    cur = conn.cursor()

    for dest in dataset["destinations"]:
        city = dest["city"]

        for t in dest.get("transportation", []):
            cur.execute(
                """
                INSERT INTO transportation (city, origin, destination, mode, price, duration_hours)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                (
                    city,
                    t["origin"],
                    t["destination"],
                    t["mode"],
                    t["price"],
                    t["duration_hours"],
                ),
            )

        for h in dest.get("hotels", []):
            cur.execute(
                """
                INSERT INTO hotels (city, name, price_per_night, rating, type)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                (city, h["name"], h["price_per_night"], h["rating"], h["type"]),
            )

        for r in dest.get("restaurants", []):
            cur.execute(
                """
                INSERT INTO restaurants (city, name, cuisine, price_level, rating, estimated_cost)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                (
                    city,
                    r["name"],
                    r["cuisine"],
                    r["price_level"],
                    r["rating"],
                    r["estimated_cost"],
                ),
            )

        for a in dest.get("attractions", []):
            cur.execute(
                """
                INSERT INTO attractions (city, name, category, entry_cost, rating, duration_hours)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                (
                    city,
                    a["name"],
                    a["category"],
                    a["entry_cost"],
                    a["rating"],
                    a["duration_hours"],
                ),
            )

    conn.commit()
    cur.close()


def main():
    dataset_path = os.path.join(os.path.dirname(__file__), "datasets", "travel_data.json")
    dataset = load_dataset(dataset_path)
    conn = get_connection()
    try:
        seed_database(conn, dataset)
        print("Database seeded successfully.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
