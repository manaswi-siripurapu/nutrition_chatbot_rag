# usda_to_compact_csv.py

import json
import csv
from pathlib import Path
from typing import List, Dict, Any

# --------- CONFIG: change this to your actual USDA JSON filename ----------
INPUT_JSON_NAME = "surveyDownload.json"  # <-- put exact file name here
OUTPUT_CSV_NAME = "usda_compact.csv"
# -------------------------------------------------------------------------


# Map USDA nutrient "number" (string) -> canonical csv column key
NUTRIENT_MAP = {
    "208": "energy_kcal",
    "203": "protein_g",
    "204": "fat_g",
    "205": "carb_g",
    "269": "sugars_g",
    "291": "fiber_g",
    "307": "sodium_mg",
    "306": "potassium_mg",
    "301": "calcium_mg",
    "304": "magnesium_mg",
    "305": "phosphorus_mg",
    "303": "iron_mg",
    "309": "zinc_mg",
    "317": "selenium_ug",
    "328": "vitaminD_ug",
    "418": "vitaminB12_ug",
    "421": "choline_mg",
    "601": "cholesterol_mg",
    "606": "sat_fat_g",
    "645": "monounsat_fat_g",
    "646": "polyunsat_fat_g",
}

NUTRIENT_COLUMNS = [NUTRIENT_MAP[k] for k in sorted(NUTRIENT_MAP.keys(), key=int)]


def project_paths():
    """Return input/output paths based on current file location."""
    base_dir = Path(__file__).resolve().parent
    input_path = base_dir / "data" / "json" / INPUT_JSON_NAME
    output_path = base_dir / "data" / "csv" / OUTPUT_CSV_NAME
    return input_path, output_path


# def load_input(path: Path) -> List[Dict[str, Any]]:
#     with path.open("r", encoding="utf-8") as f:
#         data = json.load(f)

#     if isinstance(data, dict) and "foods" in data and isinstance(data["foods"], list):
#         return data["foods"]
#     if isinstance(data, list):
#         return data
#     if isinstance(data, dict) and "description" in data and "foodNutrients" in data:
#         return [data]
#     raise ValueError("Input JSON not recognized as USDA foods list/single object.")

def load_input(path):
    """Load USDA JSON and return a list of food objects."""
    import json

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # If it's a dict, check for the known USDA containers
    if isinstance(data, dict):
        # Order matters: many USDA dumps use these keys
        for key in [
            "FoundationFoods",
            "SurveyFoods",
            "BrandedFoods",
            "SRLegacyFoods",
            "Foods",
            "foods",
        ]:
            if key in data and isinstance(data[key], list):
                print(f"Detected USDA container key: {key}")
                return data[key]

    # Top-level list of food objects
    if isinstance(data, list):
        print("Detected top-level list of foods")
        return data

    # Single food object
    if isinstance(data, dict) and "description" in data and "foodNutrients" in data:
        print("Detected single food object")
        return [data]

    raise ValueError("Input JSON not recognized as USDA foods list/single object.")



def extract_nutrients(food: Dict[str, Any]) -> Dict[str, Any]:
    out = {k: "" for k in NUTRIENT_COLUMNS}
    for fn in food.get("foodNutrients", []) or []:
        nutrient = fn.get("nutrient", {})
        num = nutrient.get("number") or nutrient.get("id")
        if num is None:
            continue
        num = str(num)
        key = NUTRIENT_MAP.get(num)
        if not key:
            continue
        amount = fn.get("amount")
        if isinstance(amount, (int, float)):
            if key == "energy_kcal":
                out[key] = round(float(amount), 0)
            elif key.endswith("_ug"):
                out[key] = round(float(amount), 2) if not float(amount).is_integer() else int(amount)
            else:
                out[key] = round(float(amount), 3)
        else:
            out[key] = amount
    return out


def extract_portions(food: Dict[str, Any], max_portions: int = 3) -> List[Dict[str, Any]]:
    portions_raw = food.get("foodPortions", []) or []
    portions_sorted = sorted(portions_raw, key=lambda p: p.get("sequenceNumber", 9999))
    portions = []
    for p in portions_sorted[:max_portions]:
        portions.append({
            "desc": p.get("portionDescription") or "",
            "grams": p.get("gramWeight") if p.get("gramWeight") is not None else ""
        })
    while len(portions) < max_portions:
        portions.append({"desc": "", "grams": ""})
    return portions


def extract_tags(food: Dict[str, Any]) -> List[str]:
    tags = []
    for fa in food.get("foodAttributes", []) or []:
        val = fa.get("value")
        name = fa.get("name")
        if val:
            tags.append(str(val))
        elif name:
            tags.append(str(name))
    seen = set()
    out = []
    for t in tags:
        if t in seen:
            continue
        seen.add(t)
        out.append(t)
    return out


def extract_ingredients(food: Dict[str, Any]) -> str:
    parts = []
    for ing in food.get("inputFoods", []) or []:
        desc = ing.get("ingredientDescription") or ing.get("foodDescription") or ""
        amt = ing.get("ingredientWeight") if ing.get("ingredientWeight") is not None else ing.get("amount", "")
        if desc:
            if amt != "":
                parts.append(f"{desc}:{amt}g")
            else:
                parts.append(desc)
    return "; ".join(parts)


def extract_category(food: Dict[str, Any]) -> Dict[str, Any]:
    cat_desc = None
    cat_code = None
    w = food.get("wweiaFoodCategory") or {}
    if w:
        cat_desc = w.get("wweiaFoodCategoryDescription") or cat_desc
        cat_code = w.get("wweiaFoodCategoryCode") or cat_code

    if not cat_desc:
        for fa in (food.get("foodAttributes") or []):
            if fa.get("name") == "WWEIA Category description":
                cat_desc = fa.get("value")
                break

    if not cat_desc:
        cat_desc = food.get("foodCategory") or food.get("foodClass") or ""

    return {"description": cat_desc or "", "code": cat_code or ""}


def build_summary(description: str, nutrients: Dict[str, Any],
                  portions: List[Dict[str, Any]], category_desc: str = None) -> str:
    energy = nutrients.get("energy_kcal", "")
    protein = nutrients.get("protein_g", "")
    carbs = nutrients.get("carb_g", "")
    fat = nutrients.get("fat_g", "")

    macro_parts = []
    if energy != "":
        macro_parts.append(f"{energy} kcal")
    if protein != "":
        macro_parts.append(f"{protein} g protein")
    if carbs != "":
        macro_parts.append(f"{carbs} g carbs")
    if fat != "":
        macro_parts.append(f"{fat} g fat")
    macro_text = ", ".join(macro_parts) if macro_parts else ""

    portion_text = ""
    if portions and portions[0].get("desc") and portions[0].get("grams"):
        portion_text = f" Common portion: {portions[0]['desc']} (~{portions[0]['grams']} g)."

    cat_prefix = f"{category_desc} — " if category_desc else ""
    summary = f"{cat_prefix}{description} (per 100 g): {macro_text}.{(' ' + portion_text) if portion_text else ''}"
    return summary.strip()


def food_to_row(food: Dict[str, Any]) -> Dict[str, Any]:
    fdc_id = food.get("fdcId", "")
    desc = food.get("description", "") or ""
    pub_date = food.get("publicationDate", "") or ""
    category = extract_category(food)
    tags = extract_tags(food)
    portions = extract_portions(food, max_portions=3)
    ingredients = extract_ingredients(food)
    nutrients = extract_nutrients(food)
    summary = build_summary(desc, nutrients, portions, category.get("description"))

    row = {
        "fdcId": fdc_id,
        "description": desc,
        "category_desc": category.get("description", ""),
        "category_code": category.get("code", ""),
        "publicationDate": pub_date,
        "tags": "|".join(tags),
        "ingredients": ingredients,
        "summary": summary,
    }

    for i, p in enumerate(portions, start=1):
        row[f"portion{i}_desc"] = p.get("desc", "")
        row[f"portion{i}_grams"] = p.get("grams", "")

    row.update(nutrients)
    return row


def write_csv(rows: List[Dict[str, Any]], out_path: Path):
    fixed_cols = [
        "fdcId", "description", "category_desc", "category_code",
        "publicationDate", "tags", "ingredients", "summary"
    ]
    portion_cols = []
    for i in range(1, 4):
        portion_cols.extend([f"portion{i}_desc", f"portion{i}_grams"])

    header = fixed_cols + portion_cols + NUTRIENT_COLUMNS

    out_path.parent.mkdir(parents=True, exist_ok=True)

    with out_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            safe_row = {k: r.get(k, "") for k in header}
            writer.writerow(safe_row)


def main():
    input_path, output_path = project_paths()
    print(f"Reading:  {input_path}")
    foods = load_input(input_path)
    rows = []
    for food in foods:
        try:
            rows.append(food_to_row(food))
        except Exception as e:
            print(f"Warning: failed to process fdcId={food.get('fdcId')}: {e}")

    write_csv(rows, output_path)
    print(f"Wrote {len(rows)} rows to {output_path}")


if __name__ == "__main__":
    main()
