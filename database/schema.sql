-- PostgreSQL schema for the Distributed Travel Planner
-- Run this once when the database container starts

-- Trip requests submitted by users
CREATE TABLE IF NOT EXISTS trips (
    id VARCHAR(36) PRIMARY KEY,
    destination VARCHAR(100) NOT NULL,
    origin VARCHAR(100) NOT NULL,
    num_days INTEGER NOT NULL,
    num_travelers INTEGER NOT NULL,
    budget DECIMAL(10,2) NOT NULL,
    preferences TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Individual task results from workers (transportation, hotel, restaurant, attraction)
CREATE TABLE IF NOT EXISTS task_results (
    id SERIAL PRIMARY KEY,
    trip_id VARCHAR(36) NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    task_type VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    result_data JSONB,
    error_message TEXT,
    retry_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE(trip_id, task_type)
);

-- Final aggregated itineraries
CREATE TABLE IF NOT EXISTS itineraries (
    trip_id VARCHAR(36) PRIMARY KEY REFERENCES trips(id) ON DELETE CASCADE,
    day_by_day JSONB NOT NULL,
    estimated_total_cost DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_trips_status ON trips(status);
CREATE INDEX IF NOT EXISTS idx_task_results_trip_id ON task_results(trip_id);
CREATE INDEX IF NOT EXISTS idx_task_results_type ON task_results(task_type);
