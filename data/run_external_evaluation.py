import ast
import json
import re
import requests
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
MAIN_FILE = BASE / "main.py"
REVIEW_FILE = BASE / "data" / "external_review.csv"
PREDICTION_FILE = BASE / "data" / "external_predictions.csv"
DETAIL_FILE = BASE / "data" / "external_evaluation_details.csv"
SUMMARY_FILE = BASE / "data" / "external_evaluation_summary.csv"

ATTRIBUTES = [
    "product_type", "colour", "material", "fit", "pattern"
]

EXPECTED_COLUMNS = {
    "product_type": "expected_product_type",
    "colour": "expected_colour",
    "material": "expected_material",
    "fit": "expected_fit",
    "pattern": "expected_pattern"
}

# Load only MERIDIAN's extraction code.
# This prevents Streamlit from launching during import.
source = MAIN_FILE.read_text(encoding="utf-8")
tree = ast.parse(source)

required_functions = {
    "extract_attribute",
    "resolve_attribute_evidence",
    "enrich_product",
    "llm_extract_product",
    "normalize_llm_attributes",
    "validate_llm_evidence"
}

selected_nodes = []
found_functions = set()

for node in tree.body:

    if isinstance(node, ast.Assign):
        if any(
            isinstance(target, ast.Name)
            and target.id == "ATTRIBUTE_RULES"
            for target in node.targets
        ):
            selected_nodes.append(node)

    elif isinstance(node, ast.FunctionDef):
        if node.name in required_functions:
            selected_nodes.append(node)
            found_functions.add(node.name)

if found_functions != required_functions:
    missing = required_functions - found_functions
    raise RuntimeError(f"Missing functions in main.py: {missing}")

namespace = {
    "re": re,
    "json": json,
    "requests": requests
}

isolated_module = ast.Module(
    body=selected_nodes,
    type_ignores=[]
)

exec(
    compile(isolated_module, str(MAIN_FILE), "exec"),
    namespace
)

ATTRIBUTE_RULES = namespace["ATTRIBUTE_RULES"]
enrich_product = namespace["enrich_product"]
llm_extract_product = namespace["llm_extract_product"]
normalize_llm_attributes = namespace["normalize_llm_attributes"]
validate_llm_evidence = namespace["validate_llm_evidence"]

# Read manually reviewed records.
df = pd.read_csv(REVIEW_FILE, dtype=str).fillna("")

required_columns = [
    "id", "title", "description", "tags",
    *EXPECTED_COLUMNS.values()
]

missing_columns = set(required_columns) - set(df.columns)

if missing_columns:
    raise ValueError(f"Missing review columns: {missing_columns}")

if len(df) != 30 or df["id"].nunique() != 30:
    raise ValueError("Expected exactly 30 products with unique IDs.")

# Validate manual labels before running the models.
for attribute, expected_column in EXPECTED_COLUMNS.items():

    allowed = {
        value.title()
        for value in ATTRIBUTE_RULES[attribute]
    }

    invalid = set(
        df.loc[df[expected_column] != "", expected_column]
    ) - allowed

    if invalid:
        raise ValueError(
            f"Invalid labels in {expected_column}: {invalid}"
        )

print("EXTERNAL EVALUATION STARTED", flush=True)
print("Products:", len(df), flush=True)
print("Attributes:", len(ATTRIBUTES), flush=True)
print("LLM calls planned: 30", flush=True)
print("Existing main.py will not be modified.", flush=True)

product_results = []

for index, row in df.iterrows():

    product_id = str(row["id"])
    title = str(row["title"]).strip()
    description = str(row["description"]).strip()
    tags = str(row["tags"]).strip()

    # Both engines receive identical source evidence.
    combined_description = (
        description
        + "\n\nCatalogue tags: "
        + tags
    )

    print(
        f"\n[{index + 1}/30] {title}",
        flush=True
    )

    # Rules-based extraction.
    rules_output = enrich_product(
        title,
        combined_description
    )

    # One LLM request per product.
    raw_json = {}
    raw_normalized = {
        attribute: "Not identified"
        for attribute in ATTRIBUTES
    }
    validated = {
        attribute: "Not identified"
        for attribute in ATTRIBUTES
    }
    llm_error = ""

    try:
        raw_json = llm_extract_product(
            title,
            combined_description
        )

        if not isinstance(raw_json, dict):
            raise ValueError("LLM response was not a JSON object.")

        raw_normalized = normalize_llm_attributes(raw_json)

        validated = validate_llm_evidence(
            title,
            combined_description,
            raw_normalized
        )

    except Exception as error:
        llm_error = f"{type(error).__name__}: {error}"
        print("LLM ERROR:", llm_error, flush=True)

    result = {
        "id": product_id,
        "title": title,
        "llm_error": llm_error,
        "llm_original_json": json.dumps(
            raw_json,
            ensure_ascii=False
        )
    }

    for attribute in ATTRIBUTES:

        result[f"expected_{attribute}"] = row[
            EXPECTED_COLUMNS[attribute]
        ]

        result[f"rules_{attribute}"] = rules_output.get(
            attribute, "Not identified"
        )

        result[f"llm_raw_{attribute}"] = raw_normalized.get(
            attribute, "Not identified"
        )

        result[f"llm_validated_{attribute}"] = validated.get(
            attribute, "Not identified"
        )

    product_results.append(result)

    # Save after every product to preserve completed work.
    pd.DataFrame(product_results).to_csv(
        PREDICTION_FILE,
        index=False
    )

    print("Saved checkpoint.", flush=True)

# Build attribute-level evaluation.
predictions = pd.DataFrame(product_results)
detail_rows = []

model_columns = {
    "Rules": "rules",
    "LLM Raw": "llm_raw",
    "LLM Validated": "llm_validated"
}

for _, row in predictions.iterrows():

    for attribute in ATTRIBUTES:

        expected = row[f"expected_{attribute}"]

        # Unknown / unsupported manual labels are not scored.
        if not expected:
            continue

        for model_name, prefix in model_columns.items():

            predicted = row[f"{prefix}_{attribute}"]

            detail_rows.append({
                "id": row["id"],
                "title": row["title"],
                "attribute": attribute,
                "expected": expected,
                "model": model_name,
                "predicted": predicted,
                "correct": predicted == expected
            })

details = pd.DataFrame(detail_rows)
details.to_csv(DETAIL_FILE, index=False)

# Calculate accuracy and coverage on verified labels only.
summary_rows = []

for attribute in ATTRIBUTES:

    attribute_data = details[
        details["attribute"] == attribute
    ]

    for model_name in model_columns:

        model_data = attribute_data[
            attribute_data["model"] == model_name
        ]

        labelled = len(model_data)
        correct = int(model_data["correct"].sum()) if labelled else 0

        identified = (
            int(
                (model_data["predicted"] != "Not identified").sum()
            )
            if labelled else 0
        )

        summary_rows.append({
            "attribute": attribute,
            "model": model_name,
            "verified_cases": labelled,
            "correct": correct,
            "accuracy_percent": round(
                correct / labelled * 100, 2
            ) if labelled else None,
            "identified_cases": identified,
            "coverage_percent": round(
                identified / labelled * 100, 2
            ) if labelled else None
        })

summary = pd.DataFrame(summary_rows)
summary.to_csv(SUMMARY_FILE, index=False)

print("\n" + "=" * 65)
print("EXTERNAL EVALUATION COMPLETE")
print("=" * 65)

print("\nVERIFIED LABEL COUNTS")
print(
    df[list(EXPECTED_COLUMNS.values())]
    .ne("")
    .sum()
    .to_string()
)

print("\nATTRIBUTE-LEVEL RESULTS")
print(summary.to_string(index=False))

print("\nTOTAL VERIFIED ATTRIBUTE CASES:", len(details))

print("\nOVERALL RESULTS")
for model_name in model_columns:

    model_data = details[
        details["model"] == model_name
    ]

    total = len(model_data)
    correct = int(model_data["correct"].sum())

    print(
        f"{model_name}: {correct}/{total} "
        f"({correct / total * 100:.2f}%)"
        if total else f"{model_name}: No scored cases"
    )

print("\nFILES CREATED:")
print(PREDICTION_FILE)
print(DETAIL_FILE)
print(SUMMARY_FILE)

errors = predictions[
    predictions["llm_error"] != ""
]

print("\nLLM ERRORS:", len(errors))

if len(errors):
    print(errors[["id", "title", "llm_error"]].to_string(index=False))
