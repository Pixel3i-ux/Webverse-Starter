import sqlite3
import os

# Connect to the same SQLite database used by app.py
DATABASE = os.path.join("instance", "webverse.db")

sample_incidents = [
    (
        "SR-2026-DEMO01", "Rahul Sharma", "9876543210",
        "Heavy smoke and fire spotted in a ground-floor shop near the main market.",
        "Fire", "Critical", "Pending", 18.5204, 73.8567,
        "FC Road, Pune", None, 0, None,
        "Auto-classified as Fire (Critical priority)."
    ),
    (
        "SR-2026-DEMO02", "Priya Deshmukh", "9822334455",
        "Two-wheeler accident near the signal, one person injured and needs ambulance.",
        "Medical", "Critical", "Dispatched", 18.5314, 73.8446,
        "Shivajinagar Bus Stand, Pune", None, 0, None,
        "Auto-classified as Medical (Critical priority)."
    ),
    (
        "SR-2026-DEMO03", "Amit Kulkarni", "9765432109",
        "Severe waterlogging and flooding blocking the underpass after heavy rain.",
        "Flood", "High", "Verified", 18.5074, 73.8077,
        "Kothrud Underpass, Pune", None, 0, None,
        "Auto-classified as Flood (High priority)."
    ),
    (
        "SR-2026-DEMO04", "Sneha Patil", "9123456780",
        "Car collision causing major traffic jam on the highway.",
        "Accident", "High", "Pending", 18.4636, 73.8682,
        "Bibwewadi Main Road, Pune", None, 0, None,
        "Auto-classified as Accident (High priority)."
    ),
    (
        "SR-2026-DEMO05", "Anonymous", "",
        "Suspicious group trying to break into parked vehicles near the colony gate.",
        "Crime", "Medium", "Resolved", 18.5590, 73.7868,
        "Baner Road, Pune", None, 0, None,
        "Auto-classified as Crime (Medium priority)."
    )
]

def seed():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    for incident in sample_incidents:
        cursor.execute(
            """
            INSERT OR IGNORE INTO incidents (
                incident_code, reporter_name, reporter_contact, description,
                category, priority, status, latitude, longitude, location_text,
                image_path, is_duplicate, duplicate_of, ai_summary
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            incident
        )

    connection.commit()
    connection.close()
    print("Sample emergency reports added successfully!")

if __name__ == "__main__":
    seed()