import re
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import json
import time
import os
from llm_test_cases import LLM_TEST_CASES


# =====================================================
# MERIDIAN — PRODUCT INTELLIGENCE
# =====================================================

st.set_page_config(
    page_title="MERIDIAN | Product Intelligence",
    page_icon="◆",
    layout="wide"
)
# =====================================================
# MERIDIAN — DARK PURPLE THEME
# =====================================================

st.markdown("""
<style>

/* =========================================
   MERIDIAN — GLOBAL DARK PURPLE THEME
   ========================================= */

/* MAIN APPLICATION BACKGROUND */
.stApp {
    background: linear-gradient(
        135deg,
        #09080F 0%,
        #100B19 55%,
        #130D20 100%
    );
    color: #F3EEFA;
}

/* HEADER */
header[data-testid="stHeader"] {
    background: transparent;
}

/* MAIN CONTENT */
.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: #0D0A14;
    border-right: 1px solid #30203F;
}

section[data-testid="stSidebar"] h1 {
    color: #C4A0FF !important;
    letter-spacing: 3px;
}

/* TYPOGRAPHY */
h1, h2, h3, h4 {
    color: #F4EDFF !important;
    letter-spacing: 0.5px;
}

p, li {
    color: #C9C0D5;
}

label {
    color: #C9C0D5 !important;
}

/* METRIC CARDS */
div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #191124,
        #100C18
    );
    border: 1px solid #38244B;
    border-radius: 14px;
    padding: 22px;
}

div[data-testid="stMetricLabel"] {
    color: #BCA4D8;
}

div[data-testid="stMetricValue"] {
    color: #D0AEFF;
}

/* DATAFRAME CONTAINERS */
div[data-testid="stDataFrame"] {
    background: #171020;
    border: 1px solid #38244B;
    border-radius: 12px;
    overflow: hidden;
}

/* BUTTONS */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        135deg,
        #7041A5,
        #512778
    );
    color: #FFFFFF;
    border: 1px solid #9B70C9;
    border-radius: 9px;
    padding: 9px 20px;
    font-weight: 600;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #8856BD;
    border-color: #C49AFF;
    color: #FFFFFF;
}

/* INPUT FIELDS */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background-color: #171020 !important;
    color: #F4EDFF !important;
    border: 1px solid #49335E;
    border-radius: 8px;
}

/* SELECT BOXES */
div[data-baseweb="select"] > div {
    background-color: #171020;
    border-color: #49335E;
    color: #F4EDFF;
}

/* FILE UPLOADER */
div[data-testid="stFileUploader"] {
    background: #15101D;
    border: 1px dashed #7955A0;
    border-radius: 12px;
    padding: 15px;
}

/* SIDEBAR NAVIGATION */
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: #171020;
    border-radius: 8px;
    padding: 8px 12px;
    margin-bottom: 5px;
}

/* LAVENDER SELECTION ACCENT */
input[type="radio"],
input[type="checkbox"] {
    accent-color: #A78BFA;
}

/* ALERTS */
div[data-testid="stAlert"] {
    background: #191124;
    border: 1px solid #563A70;
    border-radius: 10px;
    color: #F3EEFA;
}

/* DIVIDERS */
hr {
    border-color: #38244B;
}

/* SCROLLBAR */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: #09080F;
}

::-webkit-scrollbar-thumb {
    background: #583875;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# RULE-BASED ATTRIBUTE EXTRACTION
# =====================================================

ATTRIBUTE_RULES = {
    "product_type": [
        "blazer", "shirt", "t-shirt", "trousers",
        "jeans", "dress", "jacket", "skirt",
        "coat", "sweater", "hoodie"
    ],
    "colour": [
        "black", "white", "navy", "blue",
        "red", "green", "beige", "brown",
        "grey", "pink", "cream"
    ],
    "material": [
        "cotton", "linen", "wool", "denim",
        "polyester", "silk", "leather"
    ],
    "fit": [
        "oversized", "slim", "regular", "relaxed"
    ],
    "pattern": [
        "striped", "checked", "plain",
        "floral", "printed"
    ]
}
def resolve_attribute_evidence(title, description, keywords):

    title_value = extract_attribute(title, keywords)
    description_value = extract_attribute(description, keywords)

    # Explicit negation in either source overrides positive evidence
    combined_text = f"{title} {description}".lower()

    for keyword in keywords:

        pattern = (
            r"\b(not|no|without|lacks?|free of|neither|nor)"
            r"\s+(?:\w+\s+){0,2}"
            + re.escape(keyword.lower())
            + r"\b"
        )

        if (
            re.search(pattern, combined_text)
            and keyword.title() in {title_value, description_value}
        ):
            return "Not identified"

    # Conflicting positive evidence
    # Conflicting positive evidence
    if (
        title_value != "Not identified"
        and description_value != "Not identified"
        and title_value != description_value
    ):

        compatible_fit_values = {
            "Oversized",
            "Relaxed"
        }

        if {title_value, description_value} != compatible_fit_values:
            return "Not identified"

    # Prefer title when evidence is consistent
    if title_value != "Not identified":
        return title_value

    return description_value


def extract_attribute(text, keywords):

    text = str(text).lower()

    positive_matches = set()
    negated_matches = set()

    for keyword in keywords:

        pattern = (
            r"(?<![\w-])"
            + re.escape(keyword.lower())
            + r"(?![\w-])"
        )

        matches = re.finditer(pattern, text)

        for match in matches:

            clause_start = max(
                text.rfind(".", 0, match.start()),
                text.rfind(";", 0, match.start())
            ) + 1

            context_before = text[clause_start:match.start()]
            context_after = text[match.end():match.end() + 20]

            # Reject negated attributes
            is_negated = bool(re.search(
                r"\b(not|no|without|lacks?|free of|neither|nor)\s+(?:\w+\s+){0,2}$",
                context_before
            ))

            if is_negated:
                negated_matches.add(keyword.title())
                continue

            # Reject uncertain claims
            if re.search(
                r"\b(possibly|maybe|might|may|could|perhaps|potentially)\b",
                context_before
            ):
                continue

            # Reject similarity and appearance descriptions
            if re.match(
                r"\s*-\s*(like|looking)\b",
                context_after
            ):
                continue

            positive_matches.add(keyword.title())

    # A negated mention overrides a positive mention
    if positive_matches.intersection(negated_matches):
        return "Not identified"

    # Multiple different values indicate conflicting evidence
    if len(positive_matches) > 1:
        return "Not identified"

    if len(positive_matches) == 1:
        return next(iter(positive_matches))

    return "Not identified"

def enrich_product(title, description):

    attributes = {}

    for attribute, keywords in ATTRIBUTE_RULES.items():

        attributes[attribute] = resolve_attribute_evidence(
            title,
            description,
            keywords
        )

    return attributes

def detect_attribute_conflicts(title, description):

    title_attributes = enrich_product(title, "")
    description_attributes = enrich_product("", description)

    conflicts = []

    for attribute in ATTRIBUTE_RULES.keys():

        title_value = title_attributes[attribute]
        description_value = description_attributes[attribute]

        if (
    title_value != "Not identified"
    and description_value != "Not identified"
    and title_value != description_value
    and not (
        attribute == "pattern"
        and {title_value, description_value} == {"Floral", "Printed"}
    )
):
            conflicts.append(
                f"{attribute.title()}: {title_value} vs {description_value}"
            )

    return "; ".join(conflicts) if conflicts else "None"

# =====================================================
# LLM-BASED EXTRACTION ENGINE
# =====================================================

def llm_extract_product(title, description):

    prompt = f"""
    You are a strict fashion product data extraction system.

    Extract these five attributes:
    product_type, colour, material, fit, pattern.

    ALLOWED VALUES:

    Product type:
    Shirt, T-Shirt, Blazer, Trousers, Jeans,
    Dress, Jacket, Skirt, Coat, Sweater, Hoodie

    Colour:
    Black, White, Navy, Blue, Red, Green,
    Beige, Brown, Grey, Pink, Cream

    Material:
    Cotton, Linen, Wool, Denim, Polyester,
    Silk, Leather

    Fit:
    Oversized, Slim, Regular, Relaxed

    Pattern:
    Striped, Checked, Plain, Floral, Printed

    EXTRACTION RULES:

    - Extract only explicitly supported attributes.
    - Check both the product title and description.
    - If the title and description explicitly give conflicting values for the same attribute, return "Not identified".
    - For fit only, treat "Oversized" and "Relaxed" as compatible descriptions, not conflicting values. When both appear, use the fit stated in the product title.
    - Do not automatically prefer the title or description when evidence conflicts.
    - Do not guess missing attributes.
    - Reject negated, uncertain or speculative claims.
    - Never identify a material from resemblance, texture, or appearance alone.
    - "Cotton-like" does NOT mean Cotton.
    - "Wool-like" does NOT mean Wool.
    - "Silk-like" does NOT mean Silk.
    - Only extract a material when the text explicitly identifies the product's actual material composition.
    - "Slim Fit" means "Slim".
    - "Regular Fit" means "Regular".
    - If the description contains the exact phrase "plain finish",you MUST extract pattern as "Plain".
    - "Plain finish" is an explicit pattern description, not missing information.
    - Denim is a valid material.
    - Use the exact capitalisation shown in the allowed values.
    - Return "Not identified" when an attribute is absent.
    - Return valid JSON only.

    Product title: {title}

    Description: {description}
    """

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen3:1.7b",
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "keep_alive": "30m",
            "think": False,
            "options": {
                "temperature": 0,
                "num_predict": 250
            }
        },
        timeout=300
    )

    response.raise_for_status()

    result = response.json()

    return json.loads(result["response"])

def normalize_llm_attributes(attributes):

    normalized = {}

    for attribute, allowed_values in ATTRIBUTE_RULES.items():

        value = str(
            attributes.get(attribute, "Not identified")
        ).strip().lower()
            
        # Standardise material terminology
        if attribute == "material":

            material_aliases = {
                "wool blend": "wool",
                "cotton blend": "cotton",
                "linen blend": "linen",
                "denim blend": "denim"
            }

            value = material_aliases.get(value, value)

        # Standardise fit terminology
        if attribute == "fit":

            fit_aliases = {
                "slim fit": "slim",
                "regular fit": "regular"
            }

            value = fit_aliases.get(value, value)

        matched_value = next(
            (
                item.title()
                for item in allowed_values
                if value == item.lower()
            ),
            "Not identified"
        )

        normalized[attribute] = matched_value

    return normalized

def validate_llm_evidence(title, description, attributes):

    validated = {}

    text = f"{title} {description}".lower()

    evidence_aliases = {
        "product_type": {
            "trousers": ["pants"]
        },
        "colour": {},
        "material": {},
        "fit": {
            "relaxed": ["relaxed fit", "relaxed cut"],
            "oversized": ["oversized fit", "oversized"],
            "slim": ["slim fit"],
            "regular": ["regular fit"]
        },
        "pattern": {
            "checked": [
                "checkered",
                "checkered print",
                "check pattern",
                "checker board",
                "checkerboard"
            ],
            "plain": ["solid color", "solid-colour", "solid"],
            "striped": ["stripe", "stripes"],
            "floral": ["flower pattern", "floral print"],
            "printed": ["printed"]
        }
    }

    for attribute, value in attributes.items():

        if value == "Not identified":
            validated[attribute] = value
            continue

        if attribute not in ATTRIBUTE_RULES:
            validated[attribute] = "Not identified"
            continue

        if value not in [item.title() for item in ATTRIBUTE_RULES[attribute]]:
            validated[attribute] = "Not identified"
            continue

        evidence_terms = [value.lower()]

        evidence_terms.extend(
            evidence_aliases.get(attribute, {}).get(value.lower(), [])
        )

        found_evidence = False

        for term in evidence_terms:

            pattern = (
                r"(?<![\w-])"
                + re.escape(term)
                + r"(?![\w-])"
            )

            for match in re.finditer(pattern, text):

                clause_start = max(
                    text.rfind(".", 0, match.start()),
                    text.rfind(";", 0, match.start())
                ) + 1

                context_before = text[clause_start:match.start()]

                is_negated = bool(re.search(
                    r"\b(not|no|without|lacks?|free of|neither|nor)\s+(?:\w+\s+){0,2}$",
                    context_before
                ))

                is_uncertain = bool(re.search(
                    r"\b(possibly|maybe|might|may|could|perhaps|potentially)\b",
                    context_before
                ))

                if not is_negated and not is_uncertain:
                    found_evidence = True
                    break

            if found_evidence:
                break

        validated[attribute] = (
            value if found_evidence else "Not identified"
        )

    return validated
# ====================================================
# MODEL COMPARISON ENGINE
# =====================================================

def run_model_comparison():

    comparison_results = []

    for index, test in enumerate(LLM_TEST_CASES, start=1):

        title = test["product"]
        description = test["description"]
        expected = test["expected"]

        # RULES-BASED ENGINE
        rules_start = time.perf_counter()

        rules_output = enrich_product(
            title,
            description
        )

        rules_time = time.perf_counter() - rules_start

        # LLM ENGINE
        llm_start = time.perf_counter()

        llm_raw_output = llm_extract_product(
            title,
            description
        )

        llm_pre_validation = normalize_llm_attributes(
            llm_raw_output
        )

        llm_output = validate_llm_evidence(
            title,
            description,
            llm_pre_validation
        )

        llm_time = time.perf_counter() - llm_start

        # ATTRIBUTE-LEVEL COMPARISON
        for attribute in expected:

            comparison_results.append({

                "Test ID": f"L{index:02d}",
                "Product": title,
                "Attribute": attribute,

                "Expected Output": expected[attribute],
                "Rules Output": rules_output[attribute],
                "LLM Output": llm_output[attribute],
                "LLM Raw Output": llm_pre_validation[attribute],
                "LLM Original Output": llm_raw_output.get(attribute, "Missing"),

                "Rules Correct": (
                    rules_output[attribute] == expected[attribute]
                ),

                "LLM Correct": (
                    llm_output[attribute] == expected[attribute]
                ),
                "LLM Raw Correct": (
                    llm_pre_validation[attribute] == expected[attribute]
                ),

                "Agreement": (
                    rules_output[attribute] == llm_output[attribute]
                ),

                "Rules Time (seconds)": rules_time,
                "LLM Time (seconds)": llm_time

            })

    return pd.DataFrame(comparison_results)

# =====================================================
# LLM CONFLICT DETECTION
# =====================================================

def detect_llm_attribute_conflicts(
    title_attributes,
    description_attributes
):

    conflicts = []

    for attribute in ATTRIBUTE_RULES.keys():

        title_value = title_attributes[attribute]
        description_value = description_attributes[attribute]

        if (
            title_value != "Not identified"
            and description_value != "Not identified"
            and title_value != description_value
            and not (
                attribute == "pattern"
                and {title_value, description_value} == {"Floral", "Printed"}
            )
        ):

            conflicts.append(
                f"{attribute.title()}: {title_value} vs {description_value}"
            )

    return "; ".join(conflicts) if conflicts else "None"


# =====================================================
# SAMPLE CATALOGUE
# =====================================================

sample_data = pd.DataFrame([
    {
        "product_id": "M001",
        "product_title": "Navy Blue Oversized Cotton Shirt",
        "description": "A relax++ed oversized shirt made from pure cotton."
    },
    {
        "product_id": "M002",
        "product_title": "Black Slim Fit Trousers",
        "description": "Formal trousers made from polyester fabric."
    },
    {
        "product_id": "M003",
        "product_title": "Beige Linen Blazer",
        "description": "A regular fit blazer with a minimal plain finish."
    },
    {
        "product_id": "M004",
        "product_title": "Floral Summer Dress",
        "description": "A lightweight printed dress."
    },
    {
        "product_id": "M005",
        "product_title": "Blue Denim Jacket",
        "description": "Classic regular fit jacket."
    },
    {
    "product_id": "M006",
    "product_title": "Black Cotton Shirt",
    "description": "A white linen shirt with a regular fit."
}
])


# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("◆ MERIDIAN")

st.sidebar.caption("PRODUCT INTELLIGENCE SYSTEM")

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Catalogue Analysis",
        "Attribute Enrichment",
        "Model Comparison",
        "Testing Lab"
    ]
)

st.sidebar.divider()

st.sidebar.caption("VERSION 0.1 | RULE-BASED ENGINE")


# =====================================================
# DATA INPUT
# =====================================================

st.title("MERIDIAN")
st.caption("Product Catalogue Intelligence & Attribute Enrichment")

uploaded_file = st.file_uploader(
    "Upload product catalogue (CSV)",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    if "product_title" not in df.columns:
        st.error("CSV must contain a product_title column.")
        st.stop()

    if "description" not in df.columns:
        df["description"] = ""

else:
    df = sample_data.copy()


# =====================================================
# ATTRIBUTE ENRICHMENT
# =====================================================

enriched_rows = []

for _, row in df.iterrows():

    attributes = enrich_product(
        row["product_title"],
        row["description"]
    )

    enriched_rows.append(attributes)


attributes_df = pd.DataFrame(enriched_rows)

result = pd.concat(
    [df.reset_index(drop=True), attributes_df],
    axis=1
)
result["attribute_conflicts"] = result.apply(
    lambda row: detect_attribute_conflicts(
        row["product_title"],
        row["description"]
    ),
    axis=1
)
# =====================================================
# AUTOMATED TESTING — RULES-BASED ENGINE
# =====================================================
 

attribute_columns = list(ATTRIBUTE_RULES.keys())

result["completeness"] = (
    result[attribute_columns]
    .ne("Not identified")
    .sum(axis=1)
    / len(attribute_columns)
    * 100
)

# =====================================================
# VALIDATION ENGINE
# =====================================================

def validate_product(row):

    missing_attributes = []
    invalid_attributes = []

    for attribute, allowed_values in ATTRIBUTE_RULES.items():

        value = row[attribute]

        if value == "Not identified":
            missing_attributes.append(attribute)

        elif value not in [
            item.title() for item in allowed_values
        ]:
            invalid_attributes.append(attribute)

    if invalid_attributes:
        status = "Invalid"

    elif missing_attributes:
        status = "Incomplete"

    else:
        status = "Complete"

    return pd.Series({
        "validation_status": status,
        "missing_attributes": (
            ", ".join(missing_attributes)
            if missing_attributes else "None"
        ),
        "invalid_attributes": (
            ", ".join(invalid_attributes)
            if invalid_attributes else "None"
        )
    })


validation_results = result.apply(
    validate_product,
    axis=1
)

result = pd.concat(
    [result, validation_results],
    axis=1
)
# =====================================================
# AUTOMATED TESTING — RULES-BASED ENGINE
# =====================================================

TEST_CASES = [
    {
        "product": "Black Cotton Oversized Shirt",
        "description": "A relaxed black shirt made from cotton.",
        "expected": {
            "product_type": "Shirt",
            "colour": "Black",
            "material": "Cotton",
            "fit": "Oversized",
            "pattern": "Not identified"
        }
    },
    {
        "product": "Blue Denim Jacket",
        "description": "A classic regular fit jacket.",
        "expected": {
            "product_type": "Jacket",
            "colour": "Blue",
            "material": "Denim",
            "fit": "Regular",
            "pattern": "Not identified"
        }
    },
    {
        "product": "Red Floral Summer Dress",
        "description": "A lightweight floral dress.",
        "expected": {
            "product_type": "Dress",
            "colour": "Red",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Floral"
        }
    },
    {
        "product": "Beige Linen Blazer",
        "description": "A regular fit blazer with a plain finish.",
        "expected": {
            "product_type": "Blazer",
            "colour": "Beige",
            "material": "Linen",
            "fit": "Regular",
            "pattern": "Plain"
        }
    },
    {
        "product": "White Wool Sweater",
        "description": "A slim fit striped sweater.",
        "expected": {
            "product_type": "Sweater",
            "colour": "White",
            "material": "Wool",
            "fit": "Slim",
            "pattern": "Striped"
        }
    },
    {
        "product": "Navy Blazer",
        "description": "A navy blazer, not slim fit; regular fit construction.",
        "expected": {
            "product_type": "Blazer",
            "colour": "Navy",
            "material": "Not identified",
            "fit": "Regular",
            "pattern": "Not identified"
        }
    },
    {
        "product": "Cotton-Like Shirt",
        "description": "Cotton-like texture. Material composition not disclosed.",
        "expected": {
            "product_type": "Shirt",
            "colour": "Not identified",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },
    {
        "product": "Plain-Looking Shirt",
        "description": "A plain-looking shirt; pattern has not been confirmed.",
        "expected": {
            "product_type": "Shirt",
            "colour": "Not identified",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },
    {
        "product": "Blue shirt",
        "description": "No cotton content. Possibly made from wool blend",
        "expected": {
            "product_type": "Shirt",
            "colour": "Blue",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    }
]


def run_engine_tests():

    test_results = []

    for index, test in enumerate(TEST_CASES, start=1):

        actual = enrich_product(
            test["product"],
            test["description"]
        )

        expected = test["expected"]

        for attribute in ATTRIBUTE_RULES.keys():

            expected_value = expected[attribute]
            actual_value = actual[attribute]

            passed = actual_value == expected_value

            test_results.append({
                "Test ID": f"T{index:02d}",
                "Product": test["product"],
                "Attribute": attribute,
                "Expected": expected_value,
                "Actual": actual_value,
                "Result": "PASS" if passed else "FAIL"
            })

    return pd.DataFrame(test_results)


test_results = run_engine_tests()
# =====================================================
# CONFLICT DETECTION TESTS
# =====================================================

CONFLICT_TEST_CASES = [

    {
        "product": "Black Cotton Shirt",
        "description": "A white linen shirt.",
        "expected": "Colour: Black vs White; Material: Cotton vs Linen"
    },

    {
        "product": "Floral Summer Dress",
        "description": "A lightweight printed dress.",
        "expected": "None"
    },

    {
        "product": "Blue Cotton Shirt",
        "description": "A blue shirt made from cotton.",
        "expected": "None"
    },

    {
        "product": "Classic Shirt",
        "description": "A comfortable everyday garment.",
        "expected": "None"
    }
]


def run_conflict_tests():

    test_results = []

    for index, test in enumerate(CONFLICT_TEST_CASES, start=1):

        actual = detect_attribute_conflicts(
            test["product"],
            test["description"]
        )

        expected = test["expected"]

        test_results.append({
            "Test ID": f"C{index:02d}",
            "Product": test["product"],
            "Expected": expected,
            "Actual": actual,
            "Result": "PASS" if actual == expected else "FAIL"
        })

    return pd.DataFrame(test_results)


conflict_test_results = run_conflict_tests()

total_tests = len(test_results)

passed_tests = (
    test_results["Result"] == "PASS"
).sum()

failed_tests = (
    test_results["Result"] == "FAIL"
).sum()

test_accuracy = (
    passed_tests / total_tests * 100
    if total_tests else 0
)
# =====================================================
# OVERVIEW
# =====================================================

if page == "Overview":

    st.subheader("System Overview")

    complete_count = (
        result["validation_status"] == "Complete"
    ).sum()

    incomplete_count = (
        result["validation_status"] == "Incomplete"
    ).sum()

    invalid_count = (
        result["validation_status"] == "Invalid"
    ).sum()

    overview_columns = st.columns(5)

    overview_metric_cards = [
        (overview_columns[0], "PRODUCTS ANALYSED", len(result), "#B68AFF"),
        (
            overview_columns[1],
            "AVERAGE COMPLETENESS",
            f"{result['completeness'].mean():.1f}%",
            "#7FAEFF"
        ),
        (overview_columns[2], "COMPLETE PRODUCTS", complete_count, "#78D6A3"),
        (overview_columns[3], "INCOMPLETE PRODUCTS", incomplete_count, "#E5B65C"),
        (overview_columns[4], "INVALID PRODUCTS", invalid_count, "#F07888")
    ]

    for column, label, value, color in overview_metric_cards:

        with column:

            st.markdown(
                f"""
                <div style="
                    background: linear-gradient(145deg, #191124, #100C18);
                    border: 1px solid {color}55;
                    border-radius: 14px;
                    padding: 20px;
                    min-height: 115px;
                ">
                    <div style="color: #BCA4D8; font-size: 12px;
                                letter-spacing: 1px; font-weight: 600;">
                        {label}
                    </div>
                    <div style="color: {color}; font-size: 36px;
                                font-weight: 700; margin-top: 10px;">
                        {value}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    st.subheader("Catalogue Quality at a Glance")

    overview_quality = pd.DataFrame({
        "Status": [
            "Complete",
            "Incomplete",
            "Invalid"
        ],
        "Products": [
            complete_count,
            incomplete_count,
            invalid_count
        ]
    })

    fig = px.pie(
        overview_quality,
        names="Status",
        values="Products",
        hole=0.55,
        title="Product Validation Status"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Catalogue Preview")

    st.dataframe(
        result.head(10),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing 10 of {len(result)} analysed products."
        if len(result) > 10
        else f"Showing all {len(result)} analysed products."
    )

    st.info(
        "Current engine: deterministic rule-based attribute extraction."
    )


# =====================================================
# CATALOGUE ANALYSIS
# =====================================================

elif page == "Catalogue Analysis":

    st.subheader("Catalogue Analysis")

    st.write(
        "Examine the completeness of extracted product attributes."
    )

    with st.expander("Catalogue Overview", expanded=True):

        attribute_counts = pd.DataFrame({
            "Attribute": attribute_columns,
            "Identified": [
                (result[col] != "Not identified").sum()
                for col in attribute_columns
            ],
            "Missing": [
                (result[col] == "Not identified").sum()
                for col in attribute_columns
            ]
        })

        fig = px.bar(
            attribute_counts,
            x="Attribute",
            y=["Identified", "Missing"],
            barmode="group",
            title="Attribute Identification"
        )

        st.plotly_chart(fig, use_container_width=True)
        st.subheader("Catalogue Quality Distribution")

        quality_counts = (
            result["validation_status"]
            .value_counts()
            .reindex(
                ["Complete", "Incomplete", "Invalid"],
                fill_value=0
            )
            .reset_index()
        )

        quality_counts.columns = ["Status", "Products"]

        fig = px.pie(
            quality_counts,
            names="Status",
            values="Products",
            title="Product Validation Status",
            hole=0.45
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with st.expander("Attribute Distribution", expanded=False):

        # ATTRIBUTE VALUE DISTRIBUTION

        st.divider()

        st.subheader("Attribute Distribution")

        for attribute in attribute_columns:

            distribution = (
                result[attribute]
                .value_counts()
                .drop("Not identified", errors="ignore")
                .rename_axis("Value")
                .reset_index(name="Products")
            )

            if not distribution.empty:

                fig = px.bar(
                    distribution,
                    x="Value",
                    y="Products",
                    title=f"{attribute.replace('_', ' ').title()} Distribution"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )
    with st.expander("Product Relationships", expanded=False):

        # PRODUCT TYPE VS MATERIAL ANALYSIS
        st.divider()

        st.subheader("Product Type vs Material Composition")

        composition_data = result[
            (result["product_type"] != "Not identified")
            & (result["material"] != "Not identified")
        ]

        composition_matrix = pd.crosstab(
            composition_data["product_type"],
            composition_data["material"]
        )

        if not composition_matrix.empty:

            fig = px.imshow(
                composition_matrix,
                text_auto=True,
                aspect="auto",
                labels={
                    "x": "Material",
                    "y": "Product Type",
                    "color": "Products"
                },
                title="Product Type and Material Relationship"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info(
                "Not enough identified product and material data for this analysis."
            )

        # PRODUCT TYPE VS COLOUR ANALYSIS

        st.divider()

        st.subheader("Product Type vs Colour Distribution")

        colour_data = result[
            (result["product_type"] != "Not identified")
            & (result["colour"] != "Not identified")
        ]

        colour_matrix = pd.crosstab(
            colour_data["product_type"],
            colour_data["colour"]
        )

        if not colour_matrix.empty:

            fig = px.imshow(
                colour_matrix,
                text_auto=True,
                aspect="auto",
                labels={
                    "x": "Colour",
                    "y": "Product Type",
                    "color": "Products"
                },
                title="Product Type and Colour Relationship"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info(
                "Not enough identified product and colour data for this analysis."
            )


    with st.expander("Completeness Analysis", expanded=False):

        # CATALOGUE COMPLETENESS BY PRODUCT TYPE
        st.divider()

        st.subheader("Catalogue Completeness by Product Type")

        completeness_by_type = (
            result[
                result["product_type"] != "Not identified"
            ]
            .groupby("product_type")
            .agg(
                Average_Completeness=("completeness", "mean"),
                Product_Count=("product_type", "count")
            )
            .reset_index()
        )

        if not completeness_by_type.empty:

            fig = px.bar(
                completeness_by_type,
                x="product_type",
                y="Average_Completeness",
                text="Average_Completeness",
                title="Average Catalogue Completeness by Product Type",
                labels={
                    "product_type": "Product Type",
                    "Average_Completeness": "Average Completeness (%)"
                }
            )

            fig.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.dataframe(
                completeness_by_type,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info(
                "Not enough identified product types for completeness analysis."
            )

        st.subheader("Product Completeness")

        st.dataframe(
            result[["product_title", "completeness"]],
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# ATTRIBUTE ENRICHMENT
# =====================================================

elif page == "Attribute Enrichment":

    st.subheader("Attribute Enrichment")

    st.caption(
        "Extracted attributes and validation results "
        "from the rules-based baseline."
    )

    # VALIDATION SUMMARY

    complete_count = (
        result["validation_status"] == "Complete"
    ).sum()

    incomplete_count = (
        result["validation_status"] == "Incomplete"
    ).sum()

    invalid_count = (
        result["validation_status"] == "Invalid"
    ).sum()
    conflict_count = (
        result["attribute_conflicts"] != "None"
    ).sum()
    

    col1, col2, col3, col4 = st.columns(4)

    metric_cards = [
        (col1, "COMPLETE PRODUCTS", complete_count, "#B68AFF"),
        (col2, "INCOMPLETE PRODUCTS", incomplete_count, "#E5B65C"),
        (col3, "INVALID PRODUCTS", invalid_count, "#F07888"),
        (col4, "CONFLICTING PRODUCTS", conflict_count, "#F07888")
    ]

    for column, label, value, color in metric_cards:

        with column:

            st.markdown(
                f"""
                <div style="
                    background: linear-gradient(145deg, #191124, #100C18);
                    border: 1px solid {color}55;
                    border-radius: 14px;
                    padding: 20px;
                    min-height: 115px;
                ">
                    <div style="color: #BCA4D8; font-size: 12px;
                                letter-spacing: 1px; font-weight: 600;">
                        {label}
                    </div>
                    <div style="color: {color}; font-size: 36px;
                                font-weight: 700; margin-top: 10px;">
                        {value}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    # ENRICHED CATALOGUE

    st.subheader("Enriched Product Catalogue")

    display_columns = [
        "product_id",
        "product_title",
        *attribute_columns,
        "completeness",
        "attribute_conflicts",
        "validation_status"
    ]

    st.dataframe(
        result[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Attribute Conflict Report")

    conflict_report = result[
        result["attribute_conflicts"] != "None"
    ]

    if not conflict_report.empty:

        st.dataframe(
            conflict_report[
                ["product_title", "attribute_conflicts"]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("No attribute conflicts detected.")

    st.divider()

    # MISSING ATTRIBUTE REPORT

    st.subheader("Missing Attribute Report")

    attention = result[
        result["validation_status"] != "Complete"
    ]

    if not attention.empty:

        st.dataframe(
            attention[[
                "product_id",
                "product_title",
                "missing_attributes",
                "invalid_attributes"
            ]],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success("All products passed validation.")

    # DOWNLOAD

    csv = result.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Validated Catalogue",
        data=csv,
        file_name="meridian_validated_catalogue.csv",
        mime="text/csv"
    )

# =====================================================
# MODEL COMPARISON
# =====================================================

if page == "Model Comparison":

    st.subheader("Model Comparison")

    st.caption(
        "Evaluate rules-based and LLM extraction against the same benchmark dataset."
    )

    if st.button("Run Model Comparison", type="primary"):

        with st.spinner("Running benchmark across all test products..."):

            try:
                st.session_state["comparison_results"] = (
                    run_model_comparison()
                )

            except requests.exceptions.RequestException as error:
                st.error(
                    f"LLM connection error. Check that Ollama is running. Details: {error}"
                )

            except (ValueError, KeyError, json.JSONDecodeError) as error:
                st.error(f"Benchmark processing error: {error}")

    if "comparison_results" in st.session_state:

        comparison_df = st.session_state["comparison_results"]

        st.divider()

        # OVERALL PERFORMANCE

        rules_accuracy = (
            comparison_df["Rules Correct"].mean() * 100
        )

        llm_accuracy = (
            comparison_df["LLM Correct"].mean() * 100
        )
        raw_llm_accuracy = (
            comparison_df["LLM Raw Correct"].mean() * 100
        )

        agreement = (
            comparison_df["Agreement"].mean() * 100
        )

        rules_time = (
            comparison_df.groupby("Test ID")[
                "Rules Time (seconds)"
            ].first().mean() * 1000
        )

        llm_time = (
            comparison_df.groupby("Test ID")[
                "LLM Time (seconds)"
            ].first().mean()
        )

        st.subheader("Overall Performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Rules Accuracy", f"{rules_accuracy:.1f}%")
        col2.metric("Raw LLM Accuracy", f"{raw_llm_accuracy:.1f}%")
        col3.metric("Validated LLM Accuracy", f"{llm_accuracy:.1f}%")
        col4.metric("Products Tested", comparison_df["Test ID"].nunique())

        st.divider()

        # PROCESSING TIME

        st.subheader("Processing Time")

        col1, col2 = st.columns(2)

        col1.metric(
            "Rules Engine",
            f"{rules_time:.4f} ms"
        )

        col2.metric(
            "LLM Engine",
            f"{llm_time:.3f} seconds"
        )

        st.divider()

        # ATTRIBUTE LEVEL ACCURACY

        st.subheader("Attribute-Level Accuracy")

        attribute_results = (
            comparison_df.groupby("Attribute")
            .agg(
                Rules=("Rules Correct", "mean"),
                Raw_LLM=("LLM Raw Correct", "mean"),
                Validated_LLM=("LLM Correct", "mean")
            )
            .reset_index()
        )

        attribute_results[
            ["Rules", "Raw_LLM", "Validated_LLM"]
        ] *= 100

        attribute_chart = attribute_results.melt(
            id_vars="Attribute",
            var_name="Engine",
            value_name="Accuracy"
        )

        fig = px.bar(
            attribute_chart,
            x="Attribute",
            y="Accuracy",
            color="Engine",
            barmode="group",
            range_y=[0, 100],
            title="Rules vs Raw and LLM Accuracy",
            text_auto=".1f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        # DETAILED COMPARISON

        # DETAILED COMPARISON

        st.subheader("Detailed Comparison")

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # FAILED PREDICTIONS

        st.subheader("Failed Predictions")

        failed_results = comparison_df[
            (~comparison_df["Rules Correct"])
            | (~comparison_df["LLM Correct"])
            | (~comparison_df["LLM Raw Correct"])
        ]

        if not failed_results.empty:

            st.dataframe(
                failed_results,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success("No failed predictions.")

elif page == "Testing Lab":

    st.subheader("Testing Lab")

    st.caption(
        "Automated evaluation of the rules-based attribute extraction engine."
    )

    # TEST SUMMARY

    col1, col2, col3 = st.columns(3)

    metric_cards = [
        (col1, "TOTAL TESTS", total_tests, "#B68AFF"),
        (col2, "PASSED", passed_tests, "#70D6A5"),
        (col3, "FAILED", failed_tests, "#F07888")
    ]

    for column, label, value, color in metric_cards:

        with column:

            st.markdown(
                f"""
                <div style="
                    background: linear-gradient(145deg, #191124, #100C18);
                    border: 1px solid {color}55;
                    border-radius: 14px;
                    padding: 20px;
                    min-height: 110px;
                ">
                    <div style="
                        color: #BCA4D8;
                        font-size: 12px;
                        letter-spacing: 1px;
                    ">
                        {label}
                    </div>
                    <div style="
                        color: {color};
                        font-size: 36px;
                        font-weight: 700;
                        margin-top: 10px;
                    ">
                        {value}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    # OVERALL ACCURACY

    st.subheader("Extraction Accuracy")

    st.metric(
        "Baseline Accuracy",
        f"{test_accuracy:.1f}%"
    )

    st.progress(test_accuracy / 100)

    st.caption(
        "Accuracy = correctly extracted attributes / total expected attribute checks."
    )

    st.divider()

    # ATTRIBUTE LEVEL ACCURACY

    st.subheader("Attribute-Level Performance")

    attribute_accuracy = pd.DataFrame([
        {
            "Attribute": attribute,
            "Accuracy": (
                (test_results[
                    test_results["Attribute"] == attribute
                ]["Result"] == "PASS").mean() * 100
            )
        }
        for attribute in attribute_columns
    ])

    fig = px.bar(
        attribute_accuracy,
        x="Attribute",
        y="Accuracy",
        range_y=[0, 100],
        title="Accuracy by Attribute",
        text_auto=".0f"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # DETAILED TEST REPORT

    st.subheader("Detailed Test Results")

    st.dataframe(
        test_results,
        use_container_width=True,
        hide_index=True
    )
    

    # FAILED TESTS

    st.subheader("Failed Test Investigation")

    failed_results = test_results[
        test_results["Result"] == "FAIL"
    ]

    if not failed_results.empty:

        st.error("Some extraction tests failed.")

        st.dataframe(
            failed_results,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success("All current test cases passed.")

    # EXPORT TEST REPORT

    test_csv = test_results.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Test Report",
        data=test_csv,
        file_name="meridian_test_report.csv",
        mime="text/csv"
    )

    st.divider()

    # CONFLICT DETECTION TESTING

    st.subheader("Conflict Detection Evaluation")

    conflict_total = len(conflict_test_results)

    conflict_passed = (
        conflict_test_results["Result"] == "PASS"
    ).sum()

    conflict_failed = (
        conflict_test_results["Result"] == "FAIL"
    ).sum()

    conflict_accuracy = (
        conflict_passed / conflict_total * 100
        if conflict_total else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("TOTAL CONFLICT TESTS", conflict_total)
    col2.metric("PASSED", conflict_passed)
    col3.metric("FAILED", conflict_failed)

    st.metric(
        "Conflict Detection Accuracy",
        f"{conflict_accuracy:.1f}%"
    )

    st.progress(conflict_accuracy / 100)

    st.dataframe(
        conflict_test_results,
        use_container_width=True,
        hide_index=True
    )

    if conflict_failed > 0:

        st.warning("Some conflict detection tests failed.")

    else:

        st.success("All conflict detection tests passed.")

# =====================================================
    # EXTERNAL DATASET EVALUATION
    # =====================================================

    st.divider()

    st.subheader("External Dataset Evaluation")

    st.caption(
        "Evaluation on manually verified real-world fashion catalogue data."
    )

    external_summary_path = "data/external_evaluation_summary.csv"
    external_details_path = "data/external_evaluation_details.csv"

    if (
        os.path.exists(external_summary_path)
        and os.path.exists(external_details_path)
    ):

        external_summary = pd.read_csv(external_summary_path)
        external_details = pd.read_csv(external_details_path)

        verified_count = (
            external_details["id"].nunique()
        )

        verified_labels = (
            len(external_details)
            // 3
        )

        st.caption(
            f"{verified_count} products | "
            f"{verified_labels} verified attribute labels"
        )

        # OVERALL MODEL PERFORMANCE

        st.markdown("#### Overall Model Performance")

        overall_rows = []

        for model_name in [
            "Rules",
            "LLM Raw",
            "LLM Validated"
        ]:

            model_data = external_details[
                external_details["model"] == model_name
            ]

            total = len(model_data)
            correct = int(model_data["correct"].sum())

            accuracy = (
                correct / total * 100
                if total else 0
            )

            overall_rows.append({
                "Model": model_name,
                "Correct Predictions": f"{correct}/{total}",
                "Accuracy": round(accuracy, 2)
            })

        overall_df = pd.DataFrame(overall_rows)

        metric_columns = st.columns(3)

        for column, (_, row) in zip(
            metric_columns,
            overall_df.iterrows()
        ):

            column.metric(
                row["Model"],
                f'{row["Accuracy"]:.2f}%'
            )

            column.caption(
                f'{row["Correct Predictions"]} correct'
            )

        st.dataframe(
            overall_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # ATTRIBUTE-LEVEL PERFORMANCE

        st.markdown("#### Attribute-Level Accuracy")

        accuracy_chart = px.bar(
            external_summary,
            x="attribute",
            y="accuracy_percent",
            color="model",
            barmode="group",
            range_y=[0, 100],
            text_auto=".1f",
            labels={
                "attribute": "Attribute",
                "accuracy_percent": "Accuracy (%)",
                "model": "Model"
            }
        )

        st.plotly_chart(
            accuracy_chart,
            use_container_width=True
        )

        st.markdown("#### Identification Coverage")

        coverage_chart = px.bar(
            external_summary,
            x="attribute",
            y="coverage_percent",
            color="model",
            barmode="group",
            range_y=[0, 100],
            text_auto=".1f",
            labels={
                "attribute": "Attribute",
                "coverage_percent": "Coverage (%)",
                "model": "Model"
            }
        )

        st.plotly_chart(
            coverage_chart,
            use_container_width=True
        )

        # DETAILED RESULTS

        with st.expander("View Detailed External Results"):

            st.dataframe(
                external_summary,
                use_container_width=True,
                hide_index=True
            )

            st.dataframe(
                external_details,
                use_container_width=True,
                hide_index=True
            )

        # EXPORT

        external_csv = external_details.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download External Evaluation Report",
            data=external_csv,
            file_name="meridian_external_evaluation.csv",
            mime="text/csv"
        )

        st.caption(
            "Methodology: Accuracy and coverage are calculated "
            "only against manually verified labels. This is a "
            "limited external sample and does not represent "
            "production-wide performance."
        )

    else:

        st.warning(
            "External evaluation files were not found. "
            "Run the external evaluation before viewing results."
        )



