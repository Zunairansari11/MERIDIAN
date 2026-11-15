MERIDIAN

Fashion Product Intelligence & Attribute Enrichment

MERIDIAN is a Python-based fashion product intelligence system designed to extract, validate, and analyse structured product attributes from unstructured fashion catalogue data.

It combines deterministic rule-based extraction with local Large Language Model (LLM) enrichment, then compares their predictions to examine accuracy, evidence quality, and identification coverage.

The objective is not simply to generate product attributes using AI, but to evaluate those predictions against source evidence and understand where each approach performs well or fails.

Key Features

- Product Attribute Extraction: Identifies product type, colour, material, fit, and pattern from product titles and descriptions.
- Rule-Based Extraction: Uses deterministic keyword matching and evidence safeguards as a baseline.
- LLM-Based Enrichment: Uses a locally hosted Qwen3 model through Ollama to extract product attributes.
- Evidence Validation: Checks LLM predictions against source text and supported attribute vocabularies.
- Model Comparison: Compares rule-based, raw LLM, and validated LLM predictions.
- Catalogue Analysis: Examines attribute distributions, product relationships, and catalogue completeness.
- Quality Analysis: Identifies missing attributes, conflicting predictions, and validation issues.
- Testing Lab: Presents benchmark results, test reports, and external dataset evaluation.
- Data Export: Supports CSV exports for enriched catalogues and evaluation results.

Technology Stack

Component| Technology
Programming language| Python
Dashboard| Streamlit
Data processing| Pandas, NumPy
Visualisation| Plotly
Local LLM| Qwen3 1.7B via Ollama
API communication| Requests
Data formats| CSV, Parquet

System Architecture

MERIDIAN follows a comparative extraction and validation workflow:

1. Input: Product titles, descriptions, and catalogue tags.
2. Rule Engine: Extracts attributes using predefined rules.
3. LLM Engine: Generates independent attribute predictions using a locally hosted model.
4. Normalisation: Standardises predictions against supported attribute vocabularies.
5. Evidence Validation: Checks whether predicted attributes are supported by source text.
6. Evaluation: Compares predictions against manually verified reference labels.
7. Visualisation: Displays model performance, attribute distributions, coverage, and errors.

The rule engine and LLM operate as separate extraction approaches. The validator is intended to assess source evidence rather than simply require agreement with the rule engine.

Supported Attributes

Attribute| Supported values
Product Type| Blazer, Shirt, T-Shirt, Trousers, Jeans, Dress, Jacket, Skirt, Coat, Sweater, Hoodie
Colour| Black, White, Navy, Blue, Red, Green, Beige, Brown, Grey, Pink, Cream
Material| Cotton, Linen, Wool, Denim, Polyester, Silk, Leather
Fit| Oversized, Slim, Regular, Relaxed
Pattern| Striped, Checked, Plain, Floral, Printed

Values that cannot be reliably identified are represented as "Not identified".

Evaluation Results

1. Curated Benchmark

A manually defined benchmark containing 25 test cases and 125 attribute checks.

Model| Accuracy
Rule-Based| 100.0%
Raw LLM| 92.8%
Validated LLM| 98.4%

The benchmark evaluates extraction behaviour on a controlled set of test cases. These results should not be interpreted as production-wide accuracy.

2. External Dataset Evaluation

Evaluated on 30 real-world fashion catalogue products with 89 manually verified attribute labels.

Model| Correct| Accuracy
Rule-Based| 58/89| 65.17%
Raw LLM| 75/89| 84.27%
Validated LLM| 73/89| 82.02%

The external evaluation showed that the LLM outperformed the rule-based baseline on this sample. Evidence validation slightly reduced raw LLM accuracy, indicating that validation quality remains an area for improvement.

The external results are based on a limited sample and should not be generalised to all fashion catalogues.

Project Structure

MERIDIAN/
│
├── main.py
├── llm_test_cases.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── products.parquet
│   ├── external_candidates.csv
│   ├── external_review.csv
│   ├── external_predictions.csv
│   ├── external_evaluation_details.csv
│   ├── external_evaluation_summary.csv
│   ├── run_external_evaluation.py
│   ├── select_candidates.py
│   └── create_external_review.py
│
├── app/
├── assets/
├── exports/
│
└── .streamlit/
    └── config.toml

Installation and Setup

Prerequisites

- Python 3.12
- Ollama
- Qwen3 1.7B model

1. Clone the repository

git clone <repository-url>
cd MERIDIAN

2. Create a virtual environment

python -m venv venv

Activate it on Windows PowerShell:

.\venv\Scripts\Activate.ps1

3. Install dependencies

pip install -r requirements.txt

4. Set up the local LLM

Install Ollama and download the model:

ollama pull qwen3:1.7b

Ensure the Ollama service is running before using LLM enrichment and comparison features.

5. Launch MERIDIAN

python -m streamlit run main.py

Streamlit will provide a local URL for accessing the dashboard.

Dashboard Sections

- Overview: High-level catalogue quality and product statistics.
- Catalogue Analysis: Attribute distributions, relationships, and completeness.
- Attribute Enrichment: Extracted attributes, validation results, conflicts, and exports.
- Model Comparison: Comparative performance of rule-based and LLM predictions.
- Testing Lab: Benchmark testing, conflict evaluation, and external dataset results.

Limitations and Future Improvements

- The external evaluation currently covers a limited sample of 30 products.
- Supported attribute vocabularies do not cover every possible fashion descriptor.
- Ambiguous, blended, or unsupported attributes may remain unidentified.
- Evidence validation can reject correct predictions or accept incorrect ones.
- Performance may vary across product categories, catalogue sources, and LLM models.

Future work may include broader external evaluation, improved conflict handling, expanded attribute vocabularies, and testing across additional fashion datasets and models.

Project Objective

MERIDIAN explores how structured product intelligence can be built from unstructured fashion catalogue data by combining deterministic extraction, local language models, evidence validation, and measurable evaluation.

It aims to make AI-assisted product enrichment more transparent, testable, and reliable rather than treating generated predictions as automatically correct.