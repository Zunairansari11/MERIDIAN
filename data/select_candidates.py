import pandas as pd

df = pd.read_parquet("data/products.parquet")

sample_sizes = {
    "Dress": 10,
    "Sweater": 8,
    "Hoodie": 4,
    "Skirt": 3,
    "Pants": 3,
    "T-Shirt": 2
}

keywords = {
    "colour": ["black", "white", "navy", "blue", "red", "green", "beige", "brown", "grey", "pink", "cream"],
    "material": ["cotton", "linen", "wool", "denim", "polyester", "silk", "leather"],
    "fit": ["oversized", "slim", "regular", "relaxed"],
    "pattern": ["striped", "checked", "plain", "floral", "printed", "leopard", "checker"]
}

candidates = []

for category, count in sample_sizes.items():
    subset = df[df["product_type"] == category].copy()

    text = (
        subset["title"].fillna("") + " " +
        subset["description"].fillna("") + " " +
        subset["tags"].fillna("")
    ).str.lower()

    for attribute, terms in keywords.items():
        subset[attribute + "_evidence"] = text.apply(
            lambda x: any(term in x for term in terms)
        )

    evidence_columns = [attribute + "_evidence" for attribute in keywords]
    subset["evidence_count"] = subset[evidence_columns].sum(axis=1)

    subset = subset.sort_values(
        ["evidence_count", "description"],
        ascending=[False, True]
    )

    candidates.append(subset.head(count))

result = pd.concat(candidates)

result[[
    "id", "title", "product_type", "description", "tags", "url"
]].to_csv(
    "data/external_candidates.csv",
    index=False
)

print("CANDIDATES CREATED:", len(result))
print(result["product_type"].value_counts().to_string())
print("\nSaved to data/external_candidates.csv")
