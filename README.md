MERIDIAN

Fashion Product Intelligence & Attribute Enrichment

MERIDIAN is a Python-based fashion product intelligence system designed to extract, validate, and analyse structured product attributes from unstructured fashion catalogue data.

It combines deterministic rule-based extraction with locally hosted Large Language Model (LLM) enrichment to compare predictions across accuracy, evidence quality, and identification coverage.

Rather than treating AI-generated predictions as automatically correct, MERIDIAN evaluates them against source evidence and manually verified reference labels.

The core objective: To explore how AI-assisted fashion product enrichment can become more transparent, measurable, and reliable.

## Key Features

- **Product Attribute Extraction:** Identifies product type, colour, material, fit, and pattern from product titles and descriptions.
- **Rule-Based Extraction:** Uses deterministic keyword matching and evidence safeguards as a baseline.
- **LLM-Based Enrichment:** Uses a locally hosted Qwen3 model through Ollama to extract product attributes.
- **Evidence Validation:** Checks LLM predictions against source text and supported attribute vocabularies.
- **Model Comparison:** Compares rule-based, raw LLM, and validated LLM predictions.
- **Catalogue Analysis:** Examines attribute distributions, product relationships, and catalogue completeness.
- **Quality Analysis:** Identifies missing attributes, conflicting predictions, and validation issues.
- **Testing Lab:** Presents benchmark results, test reports, and external dataset evaluation.
- **Data Export:** Supports CSV exports for enriched catalogues and evaluation results.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Dashboard | Streamlit |
| Data Processing | Pandas, NumPy |
| Visualisation | Plotly |
| Local LLM | Qwen3 1.7B via Ollama |
| API Communication | Requests |
| Data Formats | CSV, Parquet |

## System Architecture

MERIDIAN follows a comparative extraction and validation workflow:

1. **Input:** Accepts product titles, descriptions, and catalogue tags.
2. **Rule Engine:** Extracts attributes using predefined deterministic rules.
3. **LLM Engine:** Generates independent attribute predictions using a locally hosted model.
4. **Normalisation:** Standardises predictions against supported attribute vocabularies.
5. **Evidence Validation:** Checks whether predicted attributes are supported by the source text.
6. **Evaluation:** Compares predictions against manually verified reference labels.
7. **Visualisation:** Displays model performance, attribute distributions, identification coverage, and errors.

The rule engine and LLM operate as separate extraction approaches. The validator assesses source evidence rather than simply requiring agreement with the rule engine.

## Supported Attributes

| Attribute | Supported Values |
|---|---|
| Product Type | Blazer, Shirt, T-Shirt, Trousers, Jeans, Dress, Jacket, Skirt, Coat, Sweater, Hoodie |
| Colour | Black, White, Navy, Blue, Red, Green, Beige, Brown, Grey, Pink, Cream |
| Material | Cotton, Linen, Wool, Denim, Polyester, Silk, Leather |
| Fit | Oversized, Slim, Regular, Relaxed |
| Pattern | Striped, Checked, Plain, Floral, Printed |

Values that cannot be reliably identified are represented as `Not identified`.

## Evaluation Results

### 1. Curated Benchmark

A manually defined benchmark containing 25 test cases and 125 attribute checks.

| Model | Accuracy |
|---|---:|
| Rule-Based | 100.0% |
| Raw LLM | 92.8% |
| Validated LLM | 98.4% |

These results measure extraction behaviour on a controlled set of test cases and should not be interpreted as production-wide accuracy.

### 2. External Dataset Evaluation

Evaluated on 30 real-world fashion catalogue products with 89 manually verified attribute labels.

| Model | Correct Predictions | Accuracy |
|---|---:|---:|
| Rule-Based | 58/89 | 65.17% |
| Raw LLM | 75/89 | 84.27% |
| Validated LLM | 73/89 | 82.02% |

The external evaluation showed that the LLM outperformed the rule-based baseline on this sample. Evidence validation slightly reduced raw LLM accuracy, indicating that validation quality remains an area for improvement.

**Evaluation scope:** The external results are based on a limited sample of 30 products and should not be generalised to all fashion catalogues.

## Project Structure

MERIDIAN/
│
├── main.py
├── diagnose_llm.py
├── llm_test_cases.py
├── model_comparision.py
├── test_llm.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── create_external_review.py
│   ├── external_evaluation_summary.csv
│   ├── run_external_evaluation.py
│   └── select_candidates.py
│
└── .streamlit/
    └── config.toml

## Installation and Setup
 
### Prerequisites
 
- Python 3.12
- Git
- Ollama
- Qwen3 1.7B model

 
### 1. Clone the Repository
 
```bash
git clone https://github.com/Zunairansari11/MERIDIAN.git
cd MERIDIAN
```
 
Access to this private repository is required.
 
### 2. Create a Virtual Environment
 
```bash
python -m venv venv
```
 
### 3. Activate the Environment
 
For Windows PowerShell:
 
```powershell
.\venv\Scripts\Activate.ps1
```
 
### 4. Install Dependencies
 
```bash
pip install -r requirements.txt
```
 
### 5. Set Up the Local LLM
 
Install Ollama and download the Qwen3 1.7B model:
 
```bash
ollama pull qwen3:1.7b
```
 
Ensure the Ollama service is running before using LLM enrichment and model comparison.
 
### 6. Launch MERIDIAN
 
```bash
python -m streamlit run main.py
```
 
Streamlit will provide a local URL for accessing the dashboard.

## Dashboard Sections

- **Overview:** Displays high-level catalogue statistics and product information.
- **Catalogue Analysis:** Examines attribute distributions, relationships, and catalogue completeness.
- **Attribute Enrichment:** Extracts product attributes, displays validation results and conflicts, and supports data exports.
- **Model Comparison:** Compares rule-based, raw LLM, and validated LLM predictions.
- **Testing Lab:** Presents benchmark testing, conflict evaluation, test reports, and external dataset evaluation.

## Limitations and Future Improvements

- The external evaluation currently covers a limited sample of 30 products.
- Supported attribute vocabularies do not cover every possible fashion descriptor.
- Ambiguous, blended, or unsupported attributes may remain unidentified.
- Evidence validation can reject correct predictions or accept incorrect ones.
- Performance may vary across product categories, catalogue sources, and LLM models.

Future improvements may include:

- Broader external dataset evaluation.
- Improved evidence validation and conflict handling.
- Expanded attribute vocabularies.
- Testing across additional fashion datasets and LLM models.

## Project Objective

MERIDIAN explores how structured product intelligence can be built from unstructured fashion catalogue data by combining deterministic extraction, local language models, evidence validation, and measurable evaluation.

It aims to make AI-assisted product enrichment more transparent, testable, and reliable rather than treating generated predictions as automatically correct.

## Dashboard Screenshots

### Overview
![MERIDIAN Overview](screenshots/01-overview.png)

### Catalogue Analysis
![Catalogue Analysis](screenshots/02-catalogue-analysis.png)

### Attribute Enrichment
![Attribute Enrichment](screenshots/03-attribute-enrichment.png)

### Model Comparison
![Model Comparison](screenshots/04-model-comparsion.png)

### Testing Lab
![Testing Lab](screenshots/05-testing-lab.png)