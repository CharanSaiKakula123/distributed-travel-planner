"""
Transportation Worker.

Finds transportation options from the user's origin to the destination city.
Filters by budget proportion allocated to transportation.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common.base_worker import BaseWorker
from common.db_client import get_transportation, get_connection


class TransportationWorker(BaseWorker):
    def __init__(self):
        super().__init__("TransportationWorker", "transportation")

    def _fetch_and_filter(self, trip_id):
        # Fetch trip details from PostgreSQL
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT origin, destination, num_travelers, budget FROM trips WHERE id = %s",
                (trip_id,),
            )
            row = cur.fetchone()
        finally:
            conn.close()

        if not row:
            return None

        origin, destination, num_travelers, budget = row
        budget = float(budget)

        # Allocate ~20% of budget to transportation
        transport_budget = budget * 0.20

        options = get_transportation(destination, origin)

        # Filter: total price (per traveler * num_travelers) must fit within transport budget
        affordable = []
        for opt in options:
            total_price = float(opt["price"]) * num_travelers
            if total_price <= transport_budget:
                opt["total_price"] = round(total_price, 2)
                affordable.append(opt)

        # Sort by price ascending (cheapest first)
        affordable.sort(key=lambda x: float(x["price"]))

        return {
            "task_type": "transportation",
            "origin": origin,
            "destination": destination,
            "budget_allocated": round(transport_budget, 2),
            "options": affordable[:5],
        }


if __name__ == "__main__":
    worker = TransportationWorker()
    worker.start()
