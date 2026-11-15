import pandas as pd

df = pd.read_csv("data/external_candidates.csv")

df["expected_product_type"] = ""
df["expected_colour"] = ""
df["expected_material"] = ""
df["expected_fit"] = ""
df["expected_pattern"] = ""
df["verification_notes"] = ""

df.to_csv("data/external_review.csv", index=False)

print("REVIEW FILE CREATED")
print("PRODUCTS:", len(df))
print("COLUMNS:", list(df.columns))
print("Saved to data/external_review.csv")
