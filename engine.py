ACTIVITY_MULTIPLIERS = {
    1: 1.20,  # Sedentary
    2: 1.375, # Lightly Active
    3: 1.55,  # Moderately Active
    4: 1.725, # Very Active
    5: 1.90,  # Athlete / 2x Daily
}

import math

GOAL_CONFIG = {
    "recomp": {
        "kcal_delta": -250,
        "p_factor": 2.0,
        "step_floor": 8000,
        "step_bump": 2000,
        "cards": [
            {
                "title": "6-Day Push / Pull / Legs (Hypertrophy + Tension)",
                "detail": "Train each muscle group 2x/week in the 8–15 rep range, stopping 1–2 reps shy of failure (RIR 1–2) to preserve and build lean tissue in a mild deficit.",
            },
            {
                "title": "NEAT & Post-Meal Walking",
                "detail": "Anchor daily movement with 10–15 minute brisk walks after lunch and dinner to hit your step goal without spiking systemic fatigue or hunger.",
            },
            {
                "title": "Conditioning / Combat Finisher (2x/Week)",
                "detail": "Add two 20-minute moderate-intensity bag/shadowboxing or incline walk sessions post-lifting or on lower-volume days to accelerate fat oxidation.",
            },
            {
                "title": "Recovery & Protein Pacing",
                "detail": "Distribute daily protein across 3–4 meals (35–45g/meal) and maintain 7–8 hours of sleep so recovery keeps pace with high training frequency.",
            },
        ],
    },
    "cut": {
        "kcal_delta": -500,
        "p_factor": 2.2,
        "step_floor": 10000,
        "step_bump": 3000,
        "cards": [
            {
                "title": "4-Day Upper / Lower Strength Retention Split",
                "detail": "Shift to 4 heavy, focused sessions (6–10 reps, RIR 1–2) and trim junk volume by ~20% so strength stays high while recovery capacity is limited by the 500 kcal deficit.",
            },
            {
                "title": "High-NEAT Daily Step Target (10,000+ Steps)",
                "detail": "Use low-impact walking as your primary fat-loss lever—burns 300–450 extra kcal/day without draining glycogen needed for lifting.",
            },
            {
                "title": "Zone-2 Low-Impact Cardio (3x/Week)",
                "detail": "Perform 25–35 minutes of brisk incline treadmill walking or steady cycling at conversational pace (120–135 BPM) on non-leg days.",
            },
            {
                "title": "Fatigue & Muscle-Sparing Protocol",
                "detail": "Keep protein elevated at 2.2g/kg, prioritize pre-workout carbs around lifting sessions, and schedule 1 full rest day every 3–4 days.",
            },
        ],
    },
    "bulk": {
        "kcal_delta": 300,
        "p_factor": 1.8,
        "step_floor": 7000,
        "step_bump": 1000,
        "cards": [
            {
                "title": "5-Day Push / Pull / Legs / Upper / Lower",
                "detail": "Capitalize on the +300 kcal surplus with higher weekly volume (14–18 hard sets per muscle group) and strict progressive overload in weight or reps every week.",
            },
            {
                "title": "Controlled NEAT Cap (7,000–8,500 Steps)",
                "detail": "Keep daily steps steady for cardiovascular health and digestion without burning off the calorie surplus required for new muscle synthesis.",
            },
            {
                "title": "Minimal Conditioning (1–2x/Week, 15 Min)",
                "detail": "Limit high-intensity conditioning to short 15-minute sessions so systemic recovery resources go directly toward hypertrophy.",
            },
            {
                "title": "Peri-Workout Carbohydrate Fueling",
                "detail": "Place 50–60% of daily carbohydrates within 2 hours before and after resistance training to maximize training output and glycogen replenishment.",
            },
        ],
    },
    "maintain": {
        "kcal_delta": 0,
        "p_factor": 1.8,
        "step_floor": 8000,
        "step_bump": 1500,
        "cards": [
            {
                "title": "4–5 Day Balanced Strength & Athletic Split",
                "detail": "Rotate Push/Pull/Legs or Upper/Lower at moderate volume (10–14 sets/muscle/week) to maintain strength, joint resilience, and lean mass effortlessly.",
            },
            {
                "title": "Baseline Longevity Movement (8,000+ Steps)",
                "detail": "Sustain consistent daily walking to support insulin sensitivity, cardiovascular health, and stable energy at maintenance calories.",
            },
            {
                "title": "Skill & Sport Conditioning (2x/Week)",
                "detail": "Dedicate 2 sessions per week to boxing, MMA drills, mobility work, or recreational cardio for Vo2 max and athletic coordination.",
            },
            {
                "title": "Autoregulated Recovery",
                "detail": "Use maintenance calories to deload every 6–8 weeks and prioritize sleep consistency and mobility without strict tracking stress.",
            },
        ],
    },
}

# Keep compatibility with goal labels used by older clients.
GOAL_ALIASES = {
    "fat_loss": "cut",
    "lean_bulk": "bulk",
    "maintenance": "maintain",
}


def calculate_plan(profile: dict) -> dict:
    if not isinstance(profile, dict):
        raise ValueError("Profile must be a JSON object")

    sex = profile.get("sex", "male")
    sex = sex if sex in ("male", "female") else "male"
    try:
        age = float(profile.get("age", 30))
        height = float(profile.get("height", 169))
        weight = float(profile.get("weight", 85))
        steps = int(profile.get("steps", 4500))
        activity_value = float(profile.get("activity", 3))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Profile values must be numeric") from exc
    if not all(math.isfinite(value) for value in (age, height, weight, activity_value)):
        raise ValueError("Profile values must be finite")
    age = min(75.0, max(18.0, age))
    height = min(210.0, max(140.0, height))
    weight = min(160.0, max(40.0, weight))
    steps = min(20000, max(1000, steps))
    if activity_value in (1.20, 1.375, 1.55, 1.725, 1.90):
        activity_lvl = {
            1.20: 1,
            1.375: 2,
            1.55: 3,
            1.725: 4,
            1.90: 5,
        }[activity_value]
    else:
        activity_lvl = int(activity_value)
    goal = profile.get("goal", "recomp")
    goal = GOAL_ALIASES.get(goal, goal)

    # Mifflin-St Jeor BMR
    bmr = (10 * weight) + (6.25 * height) - (5 * age) + (5 if sex == "male" else -161)
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_lvl, 1.55)
    tdee = round(bmr * multiplier)

    cfg = GOAL_CONFIG.get(goal, GOAL_CONFIG["recomp"])
    target_kcal = max(1200, round(tdee + cfg["kcal_delta"]))
    p_factor = cfg["p_factor"]

    protein_g = round(weight * p_factor)
    fat_g = round((target_kcal * 0.26) / 9)
    carbs_g = max(40, round((target_kcal - (protein_g * 4) - (fat_g * 9)) / 4))
    target_kcal = protein_g * 4 + carbs_g * 4 + fat_g * 9

    step_goal = max(cfg["step_floor"], steps + cfg["step_bump"])
    step_delta = max(0, step_goal - steps)

    return {
        "bmr": round(bmr),
        "tdee": tdee,
        "targetKcal": target_kcal,
        "proteinG": protein_g,
        "carbsG": carbs_g,
        "fatG": fat_g,
        "pFactor": p_factor,
        "stepGoal": step_goal,
        "stepDelta": step_delta,
        "activityCards": cfg["cards"],
    }