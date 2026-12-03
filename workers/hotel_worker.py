"""
Hotel Worker.

Finds hotels in the destination city.
Filters by budget proportion allocated to lodging (price per night * num_nights * num_travelers).
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.base_worker import BaseWorker
from common.db_client import get_hotels, get_connection


class HotelWorker(BaseWorker):
    def __init__(self):
        super().__init__("HotelWorker", "hotel")

    def _fetch_and_filter(self, trip_id):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT destination, num_days, num_travelers, budget FROM trips WHERE id = %s",
                (trip_id,),
            )
            row = cur.fetchone()
        finally:
            conn.close()

        if not row:
            return None

        destination, num_days, num_travelers, budget = row
        budget = float(budget)
        num_nights = max(num_days - 1, 1)

        # Allocate ~35% of budget to lodging
        lodging_budget = budget * 0.35
        max_price_per_night = lodging_budget / (num_nights * num_travelers)

        hotels = get_hotels(destination, max_price_per_night)

        for h in hotels:
            h["total_price"] = round(float(h["price_per_night"]) * num_nights * num_travelers, 2)

        return {
            "task_type": "hotel",
            "city": destination,
            "num_nights": num_nights,
            "budget_allocated": round(lodging_budget, 2),
            "max_price_per_night": round(max_price_per_night, 2),
            "options": hotels[:5],
        }


if __name__ == "__main__":
    worker = HotelWorker()
    worker.start()
