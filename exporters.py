import csv
from datetime import date
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont


def write_csv(filepath: str, profile: dict, plan: dict, logged_items: list[dict], totals: dict):
    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["BioMetricLab Personalized Plan", date.today().isoformat()])
        writer.writerow([])
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Sex / Age", f"{profile['sex']} / {profile['age']} yrs"])
        writer.writerow(["Height / Weight", f"{profile['height']} cm / {profile['weight']} kg"])
        writer.writerow(["Goal / Diet", f"{profile['goal']} / {profile['diet']}"])
        writer.writerow(["BMR (kcal)", plan["bmr"]])
        writer.writerow(["TDEE (kcal)", plan["tdee"]])
        writer.writerow(["Target Calories (kcal)", plan["targetKcal"]])
        writer.writerow(["Target Protein (g)", plan["proteinG"]])
        writer.writerow(["Target Carbs (g)", plan["carbsG"]])
        writer.writerow(["Target Fats (g)", plan["fatG"]])
        writer.writerow(["Daily Step Goal", plan["stepGoal"]])
        writer.writerow([])
        writer.writerow(["Logged Meal Item", "Servings", "Calories", "Protein (g)", "Carbs (g)", "Fats (g)"])
        for item in logged_items:
            writer.writerow([item["name"], item["qty"], item["kcal"], item["p"], item["c"], item["f"]])
        writer.writerow(["TOTAL LOGGED", "", totals["kcal"], totals["p"], totals["c"], totals["f"]])
        writer.writerow([])
        writer.writerow(["Health Advisory", "For general fitness and informational purposes only; not intended for medical use, diagnosis, or treatment."])


def write_png(filepath: str, profile: dict, plan: dict, logged_items: list[dict], totals: dict):
    img = Image.new("RGB", (1120, 720), "#090d16")
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 1100, 700], outline="#10b981", width=3)

    font_lg = ImageFont.load_default(size=26)
    font_md = ImageFont.load_default(size=16)
    font_sm = ImageFont.load_default(size=14)

    draw.text((48, 48), "BioMetricLab * Personalized Nutrition & Activity Blueprint", fill="#10b981", font=font_lg)
    draw.text(
        (48, 86),
        f"Profile: {profile['age']}y {profile['sex'].upper()} | {profile['height']} cm | {profile['weight']} kg | Goal: {profile['goal'].upper()} | Diet: {profile['diet'].upper()}",
        fill="#9ca3af",
        font=font_md,
    )

    cards = [
        ("TARGET CALORIES", f"{plan['targetKcal']} kcal", f"TDEE: {plan['tdee']} kcal"),
        ("PROTEIN", f"{plan['proteinG']} g", f"{plan['pFactor']}g / kg"),
        ("CARBS / FATS", f"{plan['carbsG']}g / {plan['fatG']}g", f"BMR: {plan['bmr']} kcal"),
        ("STEP GOAL", f"{plan['stepGoal']:,}", "Daily NEAT Target"),
    ]
    for idx, (label, val, sub) in enumerate(cards):
        x = 48 + idx * 258
        draw.rounded_rectangle([x, 128, x + 242, 244], radius=10, fill="#111827", outline="#1f2937")
        draw.text((x + 16, 144), label, fill="#9ca3af", font=font_sm)
        draw.text((x + 16, 174), val, fill="#f3f4f6", font=font_lg)
        draw.text((x + 16, 212), sub, fill="#10b981", font=font_sm)

    draw.text((48, 276), "Selected Daily Meal Plan:", fill="#f3f4f6", font=font_md)
    y = 310
    for item in logged_items[:9]:
        line = f"* {item['name']} ({item['qty']}x) * {item['kcal']} kcal | P: {item['p']}g | C: {item['c']}g | F: {item['f']}g"
        draw.text((60, y), line, fill="#d1d5db", font=font_sm)
        y += 32

    draw.text(
        (48, 645),
        f"Logged Totals: {totals['kcal']} kcal | Protein: {totals['p']}g | Carbs: {totals['c']}g | Fats: {totals['f']}g",
        fill="#10b981",
        font=font_md,
    )
    img.save(filepath, "PNG")


def write_pdf(filepath: str, profile: dict, plan: dict, logged_items: list[dict], totals: dict):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, "BioMetricLab - Personalized Fitness & Nutrition Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f"Generated on {date.today().isoformat()}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "1. Biometrics & Daily Targets", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    summary_rows = [
        f"Profile: {profile['age']} yrs | {profile['sex'].upper()} | {profile['height']} cm | {profile['weight']} kg",
        f"Goal: {profile['goal'].upper()} | Diet: {profile['diet'].upper()}",
        f"BMR: {plan['bmr']} kcal | Maintenance TDEE: {plan['tdee']} kcal | Target Intake: {plan['targetKcal']} kcal",
        f"Macros: Protein {plan['proteinG']}g ({plan['pFactor']}g/kg) | Carbs {plan['carbsG']}g | Fats {plan['fatG']}g",
        f"Daily Step Target: {plan['stepGoal']:,} steps/day",
    ]
    for row in summary_rows:
        pdf.cell(0, 6, row, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "2. Selected Daily Food Plan", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(95, 7, "Food Item", border=1)
    pdf.cell(20, 7, "Qty", border=1, align="C")
    pdf.cell(20, 7, "Kcal", border=1, align="C")
    pdf.cell(18, 7, "P (g)", border=1, align="C")
    pdf.cell(18, 7, "C (g)", border=1, align="C")
    pdf.cell(19, 7, "F (g)", border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9)
    for item in logged_items:
        pdf.cell(95, 7, item["name"][:48], border=1)
        pdf.cell(20, 7, f"{item['qty']}x", border=1, align="C")
        pdf.cell(20, 7, str(item["kcal"]), border=1, align="C")
        pdf.cell(18, 7, str(item["p"]), border=1, align="C")
        pdf.cell(18, 7, str(item["c"]), border=1, align="C")
        pdf.cell(19, 7, str(item["f"]), border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(115, 7, "TOTAL LOGGED", border=1)
    pdf.cell(20, 7, str(totals["kcal"]), border=1, align="C")
    pdf.cell(18, 7, str(totals["p"]), border=1, align="C")
    pdf.cell(18, 7, str(totals["c"]), border=1, align="C")
    pdf.cell(19, 7, str(totals["f"]), border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(90, 90, 90)
    pdf.multi_cell(
        0,
        5,
        "Clinical References: Mifflin-St Jeor RMR (PMID: 2305711); Morton et al. Protein Meta-Analysis (PMID: 28698222); "
        "Paluch et al. Daily Steps Meta-Analysis (PMID: 35247352); Longland et al. Body Recomposition (PMID: 26817506).",
    )
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(120, 120, 120)
    pdf.multi_cell(
        0,
        4.5,
        "Health Advisory: This report is generated for general fitness and educational purposes only and is not intended for medical use, diagnosis, or treatment. Consult a qualified healthcare professional before making dietary or exercise changes.",
    )
    pdf.output(filepath)