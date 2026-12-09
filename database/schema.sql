-- Table to store all emergency reports
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_code TEXT UNIQUE NOT NULL,
    reporter_name TEXT,
    reporter_contact TEXT,
    description TEXT NOT NULL,
    category TEXT DEFAULT 'Other',
    priority TEXT DEFAULT 'Medium',
    status TEXT DEFAULT 'Pending',
    latitude REAL,
    longitude REAL,
    location_text TEXT,
    image_path TEXT,
    is_duplicate INTEGER DEFAULT 0,
    duplicate_of TEXT,
    ai_summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);