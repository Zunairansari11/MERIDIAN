import pandas as pd
import time

from main import (
    enrich_product,
    llm_extract_product,
    normalize_llm_attributes,
    validate_llm_evidence
)
from llm_test_cases import LLM_TEST_CASES

def compare_models():

    results = []

    for index, test in enumerate(LLM_TEST_CASES, start=1):

        title = test["product"]
        description = test["description"]

        # Run rules-based engine
        rules_start = time.perf_counter()

        rules_output = enrich_product(
            title,
            description
        )

        rules_time = time.perf_counter() - rules_start

        # Run LLM-based engine
        llm_start = time.perf_counter()

        llm_raw_output = llm_extract_product(
            title,
            description
        )

        llm_output = normalize_llm_attributes(
            llm_raw_output
        )

        llm_output = validate_llm_evidence(
            title,
            description,
            llm_output
        )

        llm_time = time.perf_counter() - llm_start

        # Compare attribute-level predictions
        for attribute in rules_output:

            results.append({

                "Test ID": f"L{index:02d}",

                "Product": title,

                "Attribute": attribute,

                "Expected Output": test["expected"][attribute],

                "Rules Output": rules_output[attribute],

                "LLM Output": llm_output[attribute],

                "Rules Correct": (
                    "Yes"
                    if rules_output[attribute] == test["expected"][attribute]
                    else "No"
                ),

                "LLM Correct": (
                    "Yes"
                    if llm_output[attribute] == test["expected"][attribute]
                    else "No"
                ),

                "Agreement": (
                    "Agree"
                    if rules_output[attribute] == llm_output[attribute]
                    else "Disagree"
                ),

                "Rules Time (seconds)": round(rules_time, 6),

                "LLM Time (seconds)": round(llm_time, 3)

            })

    return pd.DataFrame(results)

if __name__ == "__main__":

    comparison_results = compare_models()

    print("\nMERIDIAN — MODEL COMPARISON")
    print("=" * 70)

    print(comparison_results.to_string(index=False))

    print("\nTOTAL ATTRIBUTE COMPARISONS:",
          len(comparison_results))

    print("AGREEMENTS:",
          (comparison_results["Agreement"] == "Agree").sum())

    print("DISAGREEMENTS:",
          (comparison_results["Agreement"] == "Disagree").sum())

    print("\nAVERAGE PROCESSING TIME")

    rules_average_ms = (
        comparison_results[
            "Rules Time (seconds)"
        ].mean() * 1000
    )

    llm_average_seconds = (
        comparison_results[
            "LLM Time (seconds)"
        ].mean()
    )

    print(
        f"Rules-based: {rules_average_ms:.4f} milliseconds"
    )

    print(
        f"LLM-based: {llm_average_seconds:.3f} seconds"
    )

    print("\nMODEL ACCURACY SUMMARY")
    print("=" * 50)

    for model_name, column in [
        ("Rules-based", "Rules Correct"),
        ("LLM-based", "LLM Correct")
    ]:

        accuracy = (
            comparison_results[column] == "Yes"
        ).mean() * 100

        print(
            f"{model_name} Accuracy: {accuracy:.2f}%"
        )

    print("\nATTRIBUTE-WISE ACCURACY")
    print("=" * 50)

    for attribute in comparison_results["Attribute"].unique():

        subset = comparison_results[
            comparison_results["Attribute"] == attribute
        ]

        rules_accuracy = (
            subset["Rules Correct"] == "Yes"
        ).mean() * 100

        llm_accuracy = (
            subset["LLM Correct"] == "Yes"
        ).mean() * 100

        print(f"\n{attribute.title()}")
        print(f"Rules-based: {rules_accuracy:.2f}%")
        print(f"LLM-based: {llm_accuracy:.2f}%")