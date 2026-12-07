def calculate_plan(profile: dict) -> dict:
    sex = profile.get("sex", "male")
    age = int(profile.get("age", 30))
    height = float(profile.get("height", 169))
    weight = float(profile.get("weight", 85))
    steps = int(profile.get("steps", 4500))
    activity = float(profile.get("activity", 1.55))
    goal = profile.get("goal", "recomp")

    # Mifflin-St Jeor BMR
    bmr = round(10 * weight + 6.25 * height - 5 * age + (5 if sex == "male" else -161))
    tdee = round(bmr * activity)

    goal_deltas = {
        "fat_loss": -450,
        "recomp": -250,
        "lean_bulk": 275,
        "maintenance": 0,
    }
    target_kcal = max(1300, tdee + goal_deltas.get(goal, 0))

    p_factor = 2.0 if goal in ("recomp", "fat_loss") else 1.8
    protein_g = round(weight * p_factor)
    fat_g = round((target_kcal * 0.26) / 9)
    carbs_g = round((target_kcal - (protein_g * 4) - (fat_g * 9)) / 4)
    # Re-align target_kcal so P*4 + C*4 + F*9 matches target_kcal to the exact calorie
    target_kcal = protein_g * 4 + carbs_g * 4 + fat_g * 9
    step_goal = min(12000, max(8000, steps + 3000))

    activity_cards = [
        {
            "title": "Strength Training (4–6x / week)",
            "detail": "Push / Pull / Legs progressive overload (8–12 rep range, 2 reps in reserve) to preserve or build lean tissue while managing fatigue.",
        },
        {
            "title": f"Daily NEAT & Step Target ({step_goal:,} steps)",
            "detail": f"Add two 15-minute post-meal walks to bridge your +{max(0, step_goal - steps):,} step gap without spiking appetite.",
        },
        {
            "title": "Zone-2 Conditioning (2–3x / week, 25–30 min)",
            "detail": f"Brisk incline walk, cycling, or shadowboxing at 65–75% max HR (~{round((220 - age) * 0.7)} bpm) for cardiovascular recovery.",
        },
        {
            "title": "Sleep & Hydration Anchor",
            "detail": f"7.5–8 hrs sleep and {weight * 0.035:.1f}L daily water intake to support protein synthesis and glycogen retention.",
        },
    ]

    return {
        "bmr": bmr,
        "tdee": tdee,
        "targetKcal": target_kcal,
        "proteinG": protein_g,
        "pFactor": round(p_factor, 1),
        "carbsG": carbs_g,
        "fatG": fat_g,
        "stepGoal": step_goal,
        "stepDelta": max(0, step_goal - steps),
        "activityCards": activity_cards,
    }