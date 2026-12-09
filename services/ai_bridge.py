def analyze_incident(description, latitude=None, longitude=None, recent_incidents=None):
    """
    Temporary AI helper.
    Member 3 (AI Developer) will later replace the logic inside this function
    with the real AI model, keeping the same input and output format.
    """
    text = (description or "").lower()

    # 1. Simple category & priority guess based on keywords
    if any(word in text for word in ["fire", "smoke", "burn", "explosion"]):
        category = "Fire"
        priority = "Critical"
    elif any(word in text for word in ["injured", "blood", "heart", "ambulance", "unconscious"]):
        category = "Medical"
        priority = "Critical"
    elif any(word in text for word in ["flood", "water", "trapped", "collapse", "earthquake"]):
        category = "Flood"
        priority = "High"
    elif any(word in text for word in ["accident", "crash", "hit", "road"]):
        category = "Accident"
        priority = "High"
    elif any(word in text for word in ["theft", "robbery", "fight", "weapon", "crime"]):
        category = "Crime"
        priority = "Medium"
    else:
        category = "Other"
        priority = "Medium"

    # 2. Simple duplicate check (checks if exact same description was already reported)
    is_duplicate = False
    duplicate_of = None
    if recent_incidents:
        for item in recent_incidents:
            if item["description"].strip().lower() == text.strip():
                is_duplicate = True
                duplicate_of = item["incident_code"]
                break

    return {
        "category": category,
        "priority": priority,
        "is_duplicate": is_duplicate,
        "duplicate_of": duplicate_of,
        "ai_summary": f"Auto-classified as {category} ({priority} priority)."
    }