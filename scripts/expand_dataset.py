"""
Expand the curated travel dataset.

Option A: Add new cities (London, Paris, Tokyo, Sydney, Toronto, Rome, Barcelona, Bangkok)
Option B: Add more hotels, restaurants, attractions to existing cities

Loads travel_data.json, expands it, and saves back.
"""

import json
import os


def load_dataset(path):
    with open(path, "r") as f:
        return json.load(f)


def save_dataset(path, dataset):
    with open(path, "w") as f:
        json.dump(dataset, f, indent=2)
    print(f"Saved expanded dataset to {path}")


def add_new_cities(dataset):
    """Option A: Add 8 new international cities."""
    new_cities = [
        {
            "city": "London",
            "country": "United Kingdom",
            "transportation": [
                {"origin": "New York", "destination": "London", "mode": "flight", "price": 450, "duration_hours": 7},
                {"origin": "Paris", "destination": "London", "mode": "train", "price": 80, "duration_hours": 2.5},
                {"origin": "Dublin", "destination": "London", "mode": "flight", "price": 60, "duration_hours": 1.5},
            ],
            "hotels": [
                {"name": "The Ritz London", "price_per_night": 550, "rating": 4.9, "type": "luxury"},
                {"name": "The Savoy", "price_per_night": 420, "rating": 4.8, "type": "luxury"},
                {"name": "CitizenM London", "price_per_night": 150, "rating": 4.2, "type": "mid-range"},
                {"name": "Generator London", "price_per_night": 45, "rating": 3.9, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Gordon Ramsay", "cuisine": "british", "price_level": 4, "rating": 4.7, "estimated_cost": 120},
                {"name": "Dishoom", "cuisine": "indian", "price_level": 2, "rating": 4.6, "estimated_cost": 30},
                {"name": "Borough Market", "cuisine": "british", "price_level": 2, "rating": 4.5, "estimated_cost": 25},
                {"name": "Duck & Waffle", "cuisine": "british", "price_level": 3, "rating": 4.4, "estimated_cost": 55},
            ],
            "attractions": [
                {"name": "British Museum", "category": "museum", "entry_cost": 0, "rating": 4.8, "duration_hours": 4},
                {"name": "Tower of London", "category": "museum", "entry_cost": 30, "rating": 4.6, "duration_hours": 3},
                {"name": "Buckingham Palace", "category": "attraction", "entry_cost": 0, "rating": 4.5, "duration_hours": 2},
                {"name": "London Eye", "category": "attraction", "entry_cost": 35, "rating": 4.3, "duration_hours": 1.5},
            ],
        },
        {
            "city": "Paris",
            "country": "France",
            "transportation": [
                {"origin": "New York", "destination": "Paris", "mode": "flight", "price": 480, "duration_hours": 8},
                {"origin": "London", "destination": "Paris", "mode": "train", "price": 90, "duration_hours": 2.5},
                {"origin": "Brussels", "destination": "Paris", "mode": "train", "price": 50, "duration_hours": 1.5},
            ],
            "hotels": [
                {"name": "The Ritz Paris", "price_per_night": 600, "rating": 4.9, "type": "luxury"},
                {"name": "Four Seasons George V", "price_per_night": 580, "rating": 4.9, "type": "luxury"},
                {"name": "Hotel Le Meurice", "price_per_night": 450, "rating": 4.7, "type": "luxury"},
                {"name": "Generator Paris", "price_per_night": 50, "rating": 4.0, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Le Jules Verne", "cuisine": "french", "price_level": 4, "rating": 4.8, "estimated_cost": 200},
                {"name": "Septime", "cuisine": "french", "price_level": 3, "rating": 4.7, "estimated_cost": 85},
                {"name": "Breizh Cafe", "cuisine": "french", "price_level": 2, "rating": 4.5, "estimated_cost": 25},
                {"name": "Café de Flore", "cuisine": "french", "price_level": 2, "rating": 4.3, "estimated_cost": 30},
            ],
            "attractions": [
                {"name": "Louvre Museum", "category": "museum", "entry_cost": 22, "rating": 4.8, "duration_hours": 4},
                {"name": "Eiffel Tower", "category": "attraction", "entry_cost": 25, "rating": 4.7, "duration_hours": 2},
                {"name": "Notre-Dame Cathedral", "category": "museum", "entry_cost": 0, "rating": 4.6, "duration_hours": 2},
                {"name": "Montmartre", "category": "outdoor", "entry_cost": 0, "rating": 4.5, "duration_hours": 3},
            ],
        },
        {
            "city": "Tokyo",
            "country": "Japan",
            "transportation": [
                {"origin": "New York", "destination": "Tokyo", "mode": "flight", "price": 950, "duration_hours": 14},
                {"origin": "Osaka", "destination": "Tokyo", "mode": "train", "price": 140, "duration_hours": 2.5},
                {"origin": "Seoul", "destination": "Tokyo", "mode": "flight", "price": 200, "duration_hours": 2},
            ],
            "hotels": [
                {"name": "Park Hyatt Tokyo", "price_per_night": 450, "rating": 4.9, "type": "luxury"},
                {"name": "The Peninsula Tokyo", "price_per_night": 420, "rating": 4.8, "type": "luxury"},
                {"name": "Hotel Gracery Shinjuku", "price_per_night": 180, "rating": 4.2, "type": "mid-range"},
                {"name": "K's House Tokyo", "price_per_night": 35, "rating": 4.1, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Sukiyabashi Jiro", "cuisine": "japanese", "price_level": 4, "rating": 4.9, "estimated_cost": 400},
                {"name": "Ichiran Ramen", "cuisine": "japanese", "price_level": 1, "rating": 4.4, "estimated_cost": 15},
                {"name": "Gonpachi", "cuisine": "japanese", "price_level": 2, "rating": 4.3, "estimated_cost": 40},
                {"name": "Omoide Yokocho", "cuisine": "japanese", "price_level": 2, "rating": 4.5, "estimated_cost": 30},
            ],
            "attractions": [
                {"name": "Tokyo National Museum", "category": "museum", "entry_cost": 10, "rating": 4.6, "duration_hours": 3},
                {"name": "Senso-ji Temple", "category": "attraction", "entry_cost": 0, "rating": 4.7, "duration_hours": 2},
                {"name": "Tokyo Skytree", "category": "attraction", "entry_cost": 25, "rating": 4.5, "duration_hours": 2},
                {"name": "Ueno Park", "category": "outdoor", "entry_cost": 0, "rating": 4.4, "duration_hours": 3},
            ],
        },
        {
            "city": "Sydney",
            "country": "Australia",
            "transportation": [
                {"origin": "Auckland", "destination": "Sydney", "mode": "flight", "price": 300, "duration_hours": 3},
                {"origin": "Melbourne", "destination": "Sydney", "mode": "flight", "price": 150, "duration_hours": 1.5},
                {"origin": "Brisbane", "destination": "Sydney", "mode": "bus", "price": 60, "duration_hours": 12},
            ],
            "hotels": [
                {"name": "Park Hyatt Sydney", "price_per_night": 480, "rating": 4.9, "type": "luxury"},
                {"name": "Shangri-La Sydney", "price_per_night": 320, "rating": 4.7, "type": "luxury"},
                {"name": "Ibis Sydney", "price_per_night": 140, "rating": 4.1, "type": "mid-range"},
                {"name": "Sydney Harbour YHA", "price_per_night": 55, "rating": 4.0, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Quay", "cuisine": "australian", "price_level": 4, "rating": 4.8, "estimated_cost": 180},
                {"name": "Tetsuya's", "cuisine": "australian", "price_level": 4, "rating": 4.7, "estimated_cost": 200},
                {"name": "Bills", "cuisine": "australian", "price_level": 2, "rating": 4.4, "estimated_cost": 30},
                {"name": "Pancakes on the Rocks", "cuisine": "australian", "price_level": 1, "rating": 4.1, "estimated_cost": 20},
            ],
            "attractions": [
                {"name": "Sydney Opera House", "category": "attraction", "entry_cost": 40, "rating": 4.8, "duration_hours": 2},
                {"name": "Taronga Zoo", "category": "attraction", "entry_cost": 45, "rating": 4.6, "duration_hours": 4},
                {"name": "Art Gallery of NSW", "category": "museum", "entry_cost": 0, "rating": 4.6, "duration_hours": 3},
                {"name": "Bondi Beach", "category": "outdoor", "entry_cost": 0, "rating": 4.7, "duration_hours": 3},
            ],
        },
        {
            "city": "Toronto",
            "country": "Canada",
            "transportation": [
                {"origin": "New York", "destination": "Toronto", "mode": "flight", "price": 250, "duration_hours": 1.5},
                {"origin": "Chicago", "destination": "Toronto", "mode": "flight", "price": 180, "duration_hours": 1.5},
                {"origin": "Montreal", "destination": "Toronto", "mode": "bus", "price": 60, "duration_hours": 6},
            ],
            "hotels": [
                {"name": "The Ritz-Carlton Toronto", "price_per_night": 350, "rating": 4.8, "type": "luxury"},
                {"name": "Fairmont Royal York", "price_per_night": 280, "rating": 4.6, "type": "luxury"},
                {"name": "Delta Hotels Toronto", "price_per_night": 180, "rating": 4.2, "type": "mid-range"},
                {"name": "HI Toronto", "price_per_night": 50, "rating": 3.9, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Alo", "cuisine": "french", "price_level": 4, "rating": 4.8, "estimated_cost": 150},
                {"name": "Canoe", "cuisine": "canadian", "price_level": 3, "rating": 4.5, "estimated_cost": 85},
                {"name": "St. Lawrence Market", "cuisine": "canadian", "price_level": 2, "rating": 4.5, "estimated_cost": 25},
                {"name": "Poutini's", "cuisine": "canadian", "price_level": 1, "rating": 4.3, "estimated_cost": 15},
            ],
            "attractions": [
                {"name": "CN Tower", "category": "attraction", "entry_cost": 40, "rating": 4.6, "duration_hours": 2},
                {"name": "Royal Ontario Museum", "category": "museum", "entry_cost": 23, "rating": 4.6, "duration_hours": 3},
                {"name": "Ripley's Aquarium", "category": "attraction", "entry_cost": 40, "rating": 4.5, "duration_hours": 2},
                {"name": "High Park", "category": "outdoor", "entry_cost": 0, "rating": 4.5, "duration_hours": 3},
            ],
        },
        {
            "city": "Rome",
            "country": "Italy",
            "transportation": [
                {"origin": "London", "destination": "Rome", "mode": "flight", "price": 150, "duration_hours": 2.5},
                {"origin": "Paris", "destination": "Rome", "mode": "flight", "price": 160, "duration_hours": 2},
                {"origin": "Florence", "destination": "Rome", "mode": "train", "price": 50, "duration_hours": 1.5},
            ],
            "hotels": [
                {"name": "Hotel de Russie", "price_per_night": 450, "rating": 4.8, "type": "luxury"},
                {"name": "Hassler Roma", "price_per_night": 520, "rating": 4.9, "type": "luxury"},
                {"name": "Hotel Artemide", "price_per_night": 220, "rating": 4.4, "type": "mid-range"},
                {"name": "Beehive Hostel", "price_per_night": 40, "rating": 4.0, "type": "budget"},
            ],
            "restaurants": [
                {"name": "La Pergola", "cuisine": "italian", "price_level": 4, "rating": 4.9, "estimated_cost": 250},
                {"name": "Da Enzo al 29", "cuisine": "italian", "price_level": 2, "rating": 4.6, "estimated_cost": 35},
                {"name": "Roscioli", "cuisine": "italian", "price_level": 2, "rating": 4.5, "estimated_cost": 40},
                {"name": "Trattoria Monti", "cuisine": "italian", "price_level": 2, "rating": 4.4, "estimated_cost": 35},
            ],
            "attractions": [
                {"name": "Vatican Museums", "category": "museum", "entry_cost": 20, "rating": 4.8, "duration_hours": 3},
                {"name": "Colosseum", "category": "museum", "entry_cost": 18, "rating": 4.7, "duration_hours": 2},
                {"name": "Trevi Fountain", "category": "attraction", "entry_cost": 0, "rating": 4.6, "duration_hours": 1},
                {"name": "Borghese Gallery", "category": "museum", "entry_cost": 20, "rating": 4.7, "duration_hours": 2},
            ],
        },
        {
            "city": "Barcelona",
            "country": "Spain",
            "transportation": [
                {"origin": "Paris", "destination": "Barcelona", "mode": "train", "price": 100, "duration_hours": 6.5},
                {"origin": "Madrid", "destination": "Barcelona", "mode": "train", "price": 60, "duration_hours": 3},
                {"origin": "London", "destination": "Barcelona", "mode": "flight", "price": 120, "duration_hours": 2},
            ],
            "hotels": [
                {"name": "Hotel Arts Barcelona", "price_per_night": 380, "rating": 4.7, "type": "luxury"},
                {"name": "W Barcelona", "price_per_night": 320, "rating": 4.5, "type": "luxury"},
                {"name": "Serras Hotel", "price_per_night": 280, "rating": 4.6, "type": "boutique"},
                {"name": "Generator Barcelona", "price_per_night": 40, "rating": 4.0, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Tickets", "cuisine": "spanish", "price_level": 4, "rating": 4.8, "estimated_cost": 120},
                {"name": "Can Culleretes", "cuisine": "spanish", "price_level": 2, "rating": 4.4, "estimated_cost": 30},
                {"name": "Quimet & Quimet", "cuisine": "spanish", "price_level": 1, "rating": 4.5, "estimated_cost": 20},
                {"name": "El Xampanyet", "cuisine": "spanish", "price_level": 1, "rating": 4.4, "estimated_cost": 25},
            ],
            "attractions": [
                {"name": "Sagrada Familia", "category": "attraction", "entry_cost": 26, "rating": 4.8, "duration_hours": 2},
                {"name": "Picasso Museum", "category": "museum", "entry_cost": 15, "rating": 4.6, "duration_hours": 2},
                {"name": "Park Guell", "category": "outdoor", "entry_cost": 10, "rating": 4.6, "duration_hours": 3},
                {"name": "Gothic Quarter", "category": "outdoor", "entry_cost": 0, "rating": 4.5, "duration_hours": 3},
            ],
        },
        {
            "city": "Bangkok",
            "country": "Thailand",
            "transportation": [
                {"origin": "Singapore", "destination": "Bangkok", "mode": "flight", "price": 120, "duration_hours": 2},
                {"origin": "Tokyo", "destination": "Bangkok", "mode": "flight", "price": 300, "duration_hours": 6},
                {"origin": "Chiang Mai", "destination": "Bangkok", "mode": "bus", "price": 25, "duration_hours": 10},
            ],
            "hotels": [
                {"name": "Mandarin Oriental", "price_per_night": 400, "rating": 4.9, "type": "luxury"},
                {"name": "Siam Kempinski", "price_per_night": 350, "rating": 4.8, "type": "luxury"},
                {"name": "Ibis Bangkok", "price_per_night": 70, "rating": 4.1, "type": "mid-range"},
                {"name": "Lub d Bangkok", "price_per_night": 25, "rating": 4.2, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Le Du", "cuisine": "thai", "price_level": 4, "rating": 4.8, "estimated_cost": 100},
                {"name": "Bo.lan", "cuisine": "thai", "price_level": 3, "rating": 4.7, "estimated_cost": 70},
                {"name": "Thip Samai", "cuisine": "thai", "price_level": 1, "rating": 4.5, "estimated_cost": 10},
                {"name": "Somtum Der", "cuisine": "thai", "price_level": 2, "rating": 4.6, "estimated_cost": 25},
            ],
            "attractions": [
                {"name": "Grand Palace", "category": "attraction", "entry_cost": 15, "rating": 4.7, "duration_hours": 3},
                {"name": "Wat Arun", "category": "attraction", "entry_cost": 10, "rating": 4.6, "duration_hours": 2},
                {"name": "Bangkok National Museum", "category": "museum", "entry_cost": 4, "rating": 4.4, "duration_hours": 3},
                {"name": "Lumpini Park", "category": "outdoor", "entry_cost": 0, "rating": 4.5, "duration_hours": 3},
            ],
        },
    ]
    dataset["destinations"].extend(new_cities)
    print(f"Added {len(new_cities)} new cities (Option A)")
    return dataset


def add_more_options_to_existing(dataset):
    """Option B: Add more hotels, restaurants, attractions to existing cities."""
    additions = {
        "New York": {
            "hotels": [
                {"name": "The St. Regis New York", "price_per_night": 650, "rating": 4.9, "type": "luxury"},
                {"name": "Ace Hotel New York", "price_per_night": 200, "rating": 4.3, "type": "boutique"},
                {"name": "YOTEL New York", "price_per_night": 140, "rating": 4.1, "type": "mid-range"},
            ],
            "restaurants": [
                {"name": "Eleven Madison Park", "cuisine": "american", "price_level": 4, "rating": 4.9, "estimated_cost": 250},
                {"name": "Katz's Delicatessen", "cuisine": "american", "price_level": 2, "rating": 4.3, "estimated_cost": 25},
                {"name": "Russ & Daughters", "cuisine": "american", "price_level": 2, "rating": 4.5, "estimated_cost": 30},
            ],
            "attractions": [
                {"name": "9/11 Memorial & Museum", "category": "museum", "entry_cost": 26, "rating": 4.8, "duration_hours": 3},
                {"name": "Top of the Rock", "category": "attraction", "entry_cost": 42, "rating": 4.5, "duration_hours": 2},
                {"name": "High Line", "category": "outdoor", "entry_cost": 0, "rating": 4.6, "duration_hours": 2},
            ],
        },
        "Chicago": {
            "hotels": [
                {"name": "The Peninsula Chicago", "price_per_night": 450, "rating": 4.9, "type": "luxury"},
                {"name": "AC Hotel Chicago", "price_per_night": 190, "rating": 4.2, "type": "mid-range"},
                {"name": "Freehand Chicago", "price_per_night": 110, "rating": 4.1, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Girl & the Goat", "cuisine": "american", "price_level": 3, "rating": 4.6, "estimated_cost": 70},
                {"name": "Portillo's", "cuisine": "american", "price_level": 1, "rating": 4.3, "estimated_cost": 15},
                {"name": "Giordano's", "cuisine": "american", "price_level": 2, "rating": 4.2, "estimated_cost": 30},
            ],
            "attractions": [
                {"name": "Skydeck Chicago", "category": "attraction", "entry_cost": 35, "rating": 4.4, "duration_hours": 2},
                {"name": "Shedd Aquarium", "category": "attraction", "entry_cost": 40, "rating": 4.5, "duration_hours": 3},
                {"name": "Garfield Park Conservatory", "category": "outdoor", "entry_cost": 0, "rating": 4.6, "duration_hours": 2},
            ],
        },
        "San Francisco": {
            "hotels": [
                {"name": "Four Seasons San Francisco", "price_per_night": 480, "rating": 4.8, "type": "luxury"},
                {"name": "Hotel Nikko", "price_per_night": 220, "rating": 4.3, "type": "mid-range"},
                {"name": "HI San Francisco", "price_per_night": 55, "rating": 3.9, "type": "budget"},
            ],
            "restaurants": [
                {"name": "Benu", "cuisine": "asian", "price_level": 4, "rating": 4.8, "estimated_cost": 180},
                {"name": "Tartine Bakery", "cuisine": "american", "price_level": 1, "rating": 4.5, "estimated_cost": 12},
                {"name": "Swan Oyster Depot", "cuisine": "seafood", "price_level": 3, "rating": 4.6, "estimated_cost": 55},
            ],
            "attractions": [
                {"name": "California Academy of Sciences", "category": "museum", "entry_cost": 40, "rating": 4.7, "duration_hours": 4},
                {"name": "Coit Tower", "category": "attraction", "entry_cost": 12, "rating": 4.2, "duration_hours": 1},
                {"name": "Lands End", "category": "outdoor", "entry_cost": 0, "rating": 4.7, "duration_hours": 3},
            ],
        },
        "Los Angeles": {
            "hotels": [
                {"name": "The Ritz-Carlton", "price_per_night": 450, "rating": 4.8, "type": "luxury"},
                {"name": "Hotel Indigo", "price_per_night": 180, "rating": 4.2, "type": "mid-range"},
                {"name": "USA Hostels", "price_per_night": 60, "rating": 3.5, "type": "budget"},
            ],
            "restaurants": [
                {"name": "n/naka", "cuisine": "asian", "price_level": 4, "rating": 4.9, "estimated_cost": 200},
                {"name": "In-N-Out Burger", "cuisine": "american", "price_level": 1, "rating": 4.4, "estimated_cost": 10},
                {"name": "Gjelina", "cuisine": "american", "price_level": 3, "rating": 4.5, "estimated_cost": 55},
            ],
            "attractions": [
                {"name": "Getty Center", "category": "museum", "entry_cost": 20, "rating": 4.8, "duration_hours": 3},
                {"name": "Griffith Observatory", "category": "museum", "entry_cost": 0, "rating": 4.7, "duration_hours": 3},
                {"name": "Santa Monica Pier", "category": "outdoor", "entry_cost": 0, "rating": 4.3, "duration_hours": 3},
            ],
        },
    }

    for dest in dataset["destinations"]:
        city = dest["city"]
        if city in additions:
            add = additions[city]
            for h in add.get("hotels", []):
                dest["hotels"].append(h)
            for r in add.get("restaurants", []):
                dest["restaurants"].append(r)
            for a in add.get("attractions", []):
                dest["attractions"].append(a)
            print(f"Added options to {city} (Option B)")

    return dataset


def main():
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "datasets", "travel_data.json")
    dataset = load_dataset(path)

    original_count = len(dataset["destinations"])
    print(f"Original: {original_count} cities")

    dataset = add_new_cities(dataset)
    dataset = add_more_options_to_existing(dataset)

    save_dataset(path, dataset)

    final_count = len(dataset["destinations"])
    print(f"\nExpanded: {original_count} -> {final_count} cities (+{final_count - original_count})")


if __name__ == "__main__":
    main()
