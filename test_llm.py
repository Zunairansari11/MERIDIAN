import pandas as pd

from main import (
    llm_extract_product,
    normalize_llm_attributes
)

from llm_test_cases import LLM_TEST_CASES


def run_llm_evaluation():

    results = []

    for index, test in enumerate(LLM_TEST_CASES, start=1):

        raw_output = llm_extract_product(
            test["product"],
            test["description"]
        )

        actual = normalize_llm_attributes(raw_output)

        expected = test["expected"]

        for attribute in expected:

            results.append({
                "Test ID": f"L{index:02d}",
                "Product": test["product"],
                "Attribute": attribute,
                "Expected": expected[attribute],
                "Actual": actual[attribute],
                "Result": (
                    "PASS"
                    if actual[attribute] == expected[attribute]
                    else "FAIL"
                )
            })

    return pd.DataFrame(results)


evaluation_results = run_llm_evaluation()

print("\nLLM EVALUATION RESULTS:")
print(evaluation_results.to_string(index=False))

total = len(evaluation_results)

passed = (
    evaluation_results["Result"] == "PASS"
).sum()

failed = total - passed

accuracy = passed / total * 100 if total else 0

print("\nTOTAL CHECKS:", total)
print("PASSED:", passed)
print("FAILED:", failed)
print("ATTRIBUTE ACCURACY:", f"{accuracy:.2f}%")