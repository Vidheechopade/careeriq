"""
Salary insights engine for CareerIQ.
Provides benchmark data by role, location, and experience level.
"""

import json
import os


def load_salary_data() -> dict:
    """Load salary benchmark data from JSON file."""
    path = os.path.join(os.path.dirname(__file__), "seed_data", "salary_data.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}


def get_salary_insights(role: str, location: str = None, experience_years: float = 0) -> dict:
    """Get salary insights for a role and location."""
    data = load_salary_data()

    # Find matching role
    role_lower = role.lower().strip()
    matched_role = None
    for key in data:
        if role_lower in key.lower() or key.lower() in role_lower:
            matched_role = key
            break

    if not matched_role:
        return {
            "found": False,
            "message": f"No salary data found for '{role}'. Try roles like: {', '.join(list(data.keys())[:5])}",
        }

    role_data = data[matched_role]

    # Determine experience level
    if experience_years <= 1:
        level = "entry"
        level_label = "Entry Level (0-1 years)"
    elif experience_years <= 5:
        level = "mid"
        level_label = "Mid Level (2-5 years)"
    else:
        level = "senior"
        level_label = "Senior Level (6+ years)"

    # Get location-specific data
    results = []
    target_locations = [location.title()] if location else list(role_data.keys())

    for loc in target_locations:
        loc_match = None
        for key in role_data:
            if loc.lower() in key.lower() or key.lower() in loc.lower():
                loc_match = key
                break
        if loc_match:
            salary_range = role_data[loc_match].get(level, [0, 0])
            median = round((salary_range[0] + salary_range[1]) / 2)
            results.append({
                "location": loc_match,
                "min": salary_range[0],
                "max": salary_range[1],
                "median": median,
                "level": level_label,
            })

    # If no specific location match, show all
    if not results:
        for loc, levels in role_data.items():
            salary_range = levels.get(level, [0, 0])
            median = round((salary_range[0] + salary_range[1]) / 2)
            results.append({
                "location": loc,
                "min": salary_range[0],
                "max": salary_range[1],
                "median": median,
                "level": level_label,
            })

    # Chart data for all levels at best matching location
    chart_data = []
    best_loc = results[0]["location"] if results else list(role_data.keys())[0]
    if best_loc in role_data:
        for lvl, label in [("entry", "Entry"), ("mid", "Mid"), ("senior", "Senior")]:
            r = role_data[best_loc].get(lvl, [0, 0])
            chart_data.append({"level": label, "min": r[0], "max": r[1], "median": round((r[0]+r[1])/2)})

    return {
        "found": True,
        "role": matched_role,
        "results": results,
        "chart_data": chart_data,
    }
