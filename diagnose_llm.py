from main import (
    llm_extract_product,
    normalize_llm_attributes
)

from llm_test_cases import LLM_TEST_CASES

failed_ids = ["L05", "L06", "L07", "L08", "L09"]

for index, test in enumerate(LLM_TEST_CASES, start=1):

    test_id = f"L{index:02d}"

    if test_id not in failed_ids:
        continue

    raw = llm_extract_product(
        test["product"],
        test["description"]
    )

    normalized = normalize_llm_attributes(raw)

    print("\n", "=" * 45)
    print("TEST:", test_id)
    print("PRODUCT:", test["product"])
    print("RAW OUTPUT:", raw)
    print("NORMALISED OUTPUT:", normalized)