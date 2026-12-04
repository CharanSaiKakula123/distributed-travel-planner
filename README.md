# Distributed Travel Recommendation and Planning Service

CSCI 5253: Datacenter Scale Computing — Course Project

## Overview

A distributed backend service that generates travel itineraries based on user input (destination, origin, duration, travelers, budget, preferences). The system uses a message queue to distribute independent tasks (transportation, hotel, restaurant, attraction) to separate workers, demonstrating core distributed computing concepts.

**This is an academic project using curated static data.** All prices and recommendations are sample demonstration data, not real-world offers.

## Architecture

```mermaid
graph TD
    %% User Interface
    UI[Streamlit Frontend<br/>Port 8501]
    
    %% API Layer
    API[FastAPI Backend<br/>Port 8000]
    
    %% Message Queue
    MQ[RabbitMQ<br/>Message Queue]
    
    %% Workers
    TW[Transportation<br/>Worker]
    HW[Hotel<br/>Worker]
    RW[Restaurant<br/>Worker]
    AW[Attraction<br/>Worker]
    
    %% Aggregator
    AGG[Aggregator<br/>Itinerary Builder]
    
    %% Database
    DB[(PostgreSQL<br/>Database)]
    
    %% Cache
    CACHE[(Redis<br/>Cache)]
    
    %% Storage
    MINIO[(MinIO<br/>Object Storage)]
    
    %% Data Flow
    UI -->|1. Trip Request| API
    API -->|2. Store Request| DB
    API -->|3. Publish Tasks| MQ
    MQ -->|4a. Transportation| TW
    MQ -->|4b. Hotel| HW
    MQ -->|4c. Restaurant| RW
    MQ -->|4d. Attraction| AW
    
    TW -->|5. Check Cache| CACHE
    HW -->|5. Check Cache| CACHE
    RW -->|5. Check Cache| CACHE
    AW -->|5. Check Cache| CACHE
    
    TW -.->|Cache Miss| DB
    HW -.->|Cache Miss| DB
    RW -.->|Cache Miss| DB
    AW -.->|Cache Miss| DB
    
    TW -->|6. Save Result| DB
    HW -->|6. Save Result| DB
    RW -->|6. Save Result| DB
    AW -->|6. Save Result| DB
    
    DB -->|7. All Tasks Done| AGG
    AGG -->|8. Save Itinerary| DB
    DB -->|9. Poll Status| API
    API -->|10. Display Results| UI
    
    MINIO -->|Store Dataset| DB
    
    %% Styling
    classDef frontend fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef api fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef queue fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef worker fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef db fill:#ffebee,stroke:#b71c1c,stroke-width:2px
    classDef cache fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    classDef storage fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    
    class UI frontend
    class API api
    class MQ queue
    class TW,HW,RW,AW worker
    class DB db
    class CACHE cache
    class MINIO storage
```

### Data Flow

1. User submits trip details via Streamlit
2. Streamlit calls FastAPI `POST /trips`
3. FastAPI saves the trip to PostgreSQL with status `pending`
4. FastAPI publishes 4 tasks to RabbitMQ (transportation, hotel, restaurant, attraction)
5. Workers consume tasks independently from their respective queues
6. Each worker checks Redis cache first; on cache miss, queries PostgreSQL
7. Workers filter, rank, and persist results to PostgreSQL
8. Aggregator waits for all 4 tasks, combines into a day-by-day itinerary
9. Streamlit polls `GET /trips/{trip_id}` until complete
10. Completed itinerary and costs are displayed

## Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | Streamlit | User interface: trip form, status polling, results display |
| Backend API | FastAPI | REST endpoints: `POST /trips`, `GET /trips/{id}`, `GET /health` |
| Message Queue | RabbitMQ | Distributes tasks to workers asynchronously |
| Database | PostgreSQL | Stores trips, task results, itineraries |
| Cache | Redis | Caches frequent city/category searches with TTL |
| Workers | Python (4 types) | Transportation, Hotel, Restaurant, Attraction filtering |
| Aggregator | Python | Combines worker results into day-by-day itinerary |
| Object Storage | MinIO | S3-compatible storage for the curated dataset |
| Containers | Docker Compose | Orchestrates all services locally |

## CSCI 5253 Component Categories

1. **Message marshalling/encoding** — JSON (all task messages and API payloads)
2. **RPC/API interfaces** — FastAPI REST API
3. **Message queues** — RabbitMQ (task distribution, manual acknowledgments)
4. **Databases** — PostgreSQL (trip requests, task statuses, itineraries)
5. **Key-value stores** — Redis (caching with hit/miss tracking)
6. **Containers** — Docker containers (all services containerized)
7. **Storage services** — MinIO (S3-compatible object storage for dataset)

## Directory Structure

```
distributed-travel-planner/
├── frontend/              # Streamlit app
├── api/                   # FastAPI backend (routes, models, services)
├── workers/               # 4 independent workers + common base
├── aggregator/            # Itinerary aggregation logic
├── database/              # Schema, seed script, curated dataset
├── storage/               # MinIO dataset upload script
├── tests/                 # Unit, integration, performance tests
├── scripts/               # Benchmark and failure test scripts
├── docker-compose.yml     # Service orchestration
├── .env.example           # Environment variable template
├── .gitignore             # Git ignore rules
└── README.md
```

## Setup

### Prerequisites

- Python 3.9+
- Docker Desktop (for PostgreSQL, RabbitMQ, Redis, MinIO)
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/CharanSaiKakula123/distributed-travel-planner.git
cd distributed-travel-planner
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your local values if needed
```

### 3. Start Infrastructure

```bash
docker compose up -d db rabbitmq redis minio
```

Verify all containers are healthy:

```bash
docker compose ps
```

### 4. Seed the Database

```bash
POSTGRES_HOST=localhost POSTGRES_PORT=5432 POSTGRES_USER=postgres \
POSTGRES_PASSWORD=postgres POSTGRES_DB=travel_planner \
python3 database/seed.py
```

### 5. Upload Dataset to MinIO

```bash
MINIO_HOST=localhost MINIO_PORT=9000 MINIO_ROOT_USER=minioadmin \
MINIO_ROOT_PASSWORD=minioadmin MINIO_BUCKET=travel-datasets \
python3 storage/upload_dataset.py
```

### 6. Start the API and Workers

```bash
# Terminal 1: API
POSTGRES_HOST=localhost RABBITMQ_HOST=localhost REDIS_HOST=localhost \
python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000

# Terminal 2-5: Workers (one of each type)
POSTGRES_HOST=localhost RABBITMQ_HOST=localhost REDIS_HOST=localhost \
python3 workers/transportation_worker.py

POSTGRES_HOST=localhost RABBITMQ_HOST=localhost REDIS_HOST=localhost \
python3 workers/hotel_worker.py

POSTGRES_HOST=localhost RABBITMQ_HOST=localhost REDIS_HOST=localhost \
python3 workers/restaurant_worker.py

POSTGRES_HOST=localhost RABBITMQ_HOST=localhost REDIS_HOST=localhost \
python3 workers/attraction_worker.py
```

### 7. Start the Frontend

```bash
API_BASE_URL=http://localhost:8000 streamlit run frontend/app.py
```

Open http://localhost:8501 in your browser.

### 8. Run with Full Docker Compose

```bash
docker compose up -d
```

This starts all services including the API and frontend.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /health` | GET | Check health of PostgreSQL, RabbitMQ, Redis |
| `POST /trips` | POST | Submit a trip request (returns trip ID) |
| `GET /trips/{trip_id}` | GET | Get trip status, task results, and itinerary |
| `GET /` | GET | API info |

Swagger UI: http://localhost:8000/docs

## Testing

### Unit Tests

```bash
pip install pytest
python3 -m pytest tests/unit/ -v
```

### Performance Benchmarks

```bash
python3 scripts/run_benchmarks.py --num-trips 10 --output results.csv
```

Run with different worker replica counts (1, 2, 4) via Docker Compose scaling to compare performance.

### Worker Scaling

```bash
# Scale hotel workers to 2 replicas
docker compose up -d --scale hotel_worker=2

# Scale all workers to 4 replicas each
docker compose up -d --scale transportation_worker=4 --scale hotel_worker=4 \
  --scale restaurant_worker=4 --scale attraction_worker=4
```

## Distributed Computing Concepts Demonstrated

1. **Independent task processing** — 4 separate worker types, each consuming from its own RabbitMQ queue
2. **Horizontal scaling** — Workers can be scaled independently using Docker Compose `--scale`
3. **Redis caching** — Cache check before PostgreSQL query; hit/miss tracked with TTL
4. **Fault tolerance** — Manual RabbitMQ acknowledgments; unacked tasks redeliver on crash; max 3 retries; duplicate detection
5. **Performance measurement** — Benchmark script records processing time, throughput, failures, retries

## Sample Data

The curated dataset covers 24 US and international cities with:
- 58 transportation options
- 94 hotels
- 95 restaurants
- 110 attractions

All data is sample demonstration data stored in PostgreSQL and MinIO.

## License

Academic project for CSCI 5253.
