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

-- ==========================================
-- USER ACCOUNTS
-- ==========================================
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'citizen',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- EMERGENCY RESOURCES
-- ==========================================
CREATE TABLE IF NOT EXISTS resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_name TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    availability TEXT DEFAULT 'Available',
    location TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- RESOURCE ASSIGNMENTS
-- ==========================================
CREATE TABLE IF NOT EXISTS resource_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER NOT NULL,
    incident_id INTEGER NOT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    released_at TIMESTAMP,
    status TEXT DEFAULT 'Active',
    FOREIGN KEY (resource_id) REFERENCES resources(id),
    FOREIGN KEY (incident_id) REFERENCES incidents(id)
);

-- Prevent one resource from being actively assigned
-- to multiple incidents at the same time.
CREATE UNIQUE INDEX IF NOT EXISTS
one_active_assignment_per_resource
ON resource_assignments(resource_id)
WHERE released_at IS NULL;

-- ==========================================
-- RESOURCE ASSIGNMENT HISTORY
-- ==========================================
CREATE TABLE IF NOT EXISTS assignment_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER NOT NULL,
    incident_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    notes TEXT,
    action_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resource_id) REFERENCES resources(id),
    FOREIGN KEY (incident_id) REFERENCES incidents(id)
);

-- ==========================================
-- EMERGENCY SHELTERS
-- ==========================================
CREATE TABLE IF NOT EXISTS shelters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    shelter_name TEXT NOT NULL,
    location TEXT NOT NULL,
    capacity INTEGER DEFAULT 0,
    available_capacity INTEGER DEFAULT 0,
    contact TEXT,
    status TEXT DEFAULT 'Open'
);