# GEA Challenge – Data Analytics in Applications  
Winter Term 2025/26 – Technical University of Munich (TUM)

This project was developed as part of the **GEA Data Challenge** within the course *Data Analytics in Applications* at TUM.

## Project Objective

The project addresses real-world industrial production reporting across 49 global plants within GEA’s production network.
The objective of this project is to design and implement a **robust, scalable, and reproducible data pipeline** for industrial production data.  
The framework transforms heterogeneous raw plant-level reporting data into:

- a **validated and harmonized analytical dataset**
- a **consumer-ready KPI layer**
- an **imputed and complete forecasting dataset**
- and a **plant-level forecasting solution**

The project combines:

- Medallion-based data architecture  
- Rule-based data validation  
- Business-aware data imputation  
- Statistical time-series forecasting   

---

# Introduction

Industrial reporting environments often suffer from:

- structural inconsistencies  
- heterogeneous naming conventions  
- incomplete KPI reporting  
- implausible or extreme values  

To address these challenges, this project implements a **layered Medallion Architecture**:

Raw → Structured → Curated → Consumer → Imputed  

Each layer introduces increasing levels of:

- standardization  
- validation  
- semantic consistency  
- analytical readiness  

The final output enables:

- consistent KPI calculation  
- plant-level aggregation (Layer 4 → Layer 2)  
- a one- to two-year forecasting horizon
- interactive KPI exploration  

---

# Architectural Overview

## Medallion-Based Data Pipeline

The data preparation process follows a structured multi-layer architecture:

### 1 Structured Layer
- Parsing raw Excel reports
- Standardizing schema
- Mapping attributes to relational format

### 2 Curated Layer
- Harmonizing plant identifiers
- Introducing active/inactive plant classification
- Resolving naming inconsistencies
- Ensuring structural consistency

### 3 Consumer Layer
- Applying rule-based validation
- Implementing business logic constraints
- Zero-filling semantically justified missing values
- Creating analytics-ready KPI dataset

### 4 Imputed Layer
- Applying business-aware imputation techniques
- Completing workforce and cost-related metrics
- Ensuring 0% missingness for core KPIs
- Aggregating Layer 4 to Layer 2 (plant-level)

---

# Data Validation Framework

The validation framework combines:

- Quantile-based soft validation
- μ–σ-based statistical thresholds
- Dependency-based business validation rules

This ensures:

- detection of outliers  
- prevention of implausible KPI values  
- identification of systematic reporting issues  

---

# Forecasting Approach

The forecasting solution:

- Uses statistically grounded time-series modeling
- Combines trend extrapolation and seasonal persistence
- Applies smoothing parameter λ ∈ [0,1]

The approach prioritizes

- Interpretability  
- Robustness  
- Business-consistent value ranges  

over purely predictive performance.

---

## Tech Stack

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/numpy-%23013243.svg?style=for-the-badge&logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-%23ffffff.svg?style=for-the-badge&logo=Matplotlib&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-%23FE4B4B.svg?style=for-the-badge&logo=streamlit&logoColor=white)
![Conda](https://img.shields.io/badge/Conda-44A833?style=for-the-badge&logo=anaconda&logoColor=white)

Core libraries:
- Pandas
- NumPy
- PyArrow (Parquet)
- Matplotlib
- scikit-learn

## Getting started

### 0) Prerequisites

Install:

- Git  
- Anaconda (recommended)  
- Python ≥ 3.9  
- Code editor (VSCode / PyCharm / Windsurf)

---

### 1) Clone the Repository

```bash
git clone https://github.com/thomasgottle/daia-gea-challenge.git
cd daia-gea-challenge
```

### 2) Create the Environment

This project uses a Conda environment defined in `environment.yml`.
It ensures reproducibility and compatibility across systems.

Run the following commands in your terminal:

```bash
conda env create -f environment.yml
conda activate daia
```

If the environment already exists and you need to update it:

```bash
conda env update -f environment.yml --prune
```

### 3) Contributing

Please do not commit directly to `main`.

Create a feature branch:

```bash
git checkout -b <branch-name>
git add .
git commit -m "Meaningful message"
git push -u origin <branch-name>
```


## Streamlit Integration

Streamlit was initially included in the project environment to enable potential interactive data visualization and dashboarding use cases. 
However, as the project scope evolved and shifted its primary focus toward data preparation, validation, and forecasting, data visualization was deliberately excluded from the final implementation.

To check out the Streamlit app, you can run the following command from the repository's root:

```bash
streamlit run 04_streamlit/gea-app.py
```

## Repository Structure

```text
daia-gea-challenge/
│
├── 00_input_GEA/              # Raw input data provided by GEA
│
├── 01_data/
│   ├── 01_source_raw/         # Raw reporting files
│   ├── 02_structured/         # Structured datasets
│   ├── 03_curated/            # Cleaned & harmonized datasets
│   ├── 04_consumer/           # Analytics-ready datasets
│   ├── 05_imputed/            # Imputed datasets for modeling
│   └── 06_forecast_results/   # Forecast outputs
│
├── 02_src/
│   ├── 01_data_analysis/      # Exploratory analysis
│   ├── 02_medallion_architecture/
│   │   ├── 01_raw_to_structured/
│   │   ├── 02_structured_to_curated/
│   │   ├── 03_curated_to_consumer/
│   │   └── 04_consumer_to_imputed/
│   ├── 03_data_validation/    # Rule-based validation logic
│   └── 04_data_forecasting/   # Statistical forecasting models
│
├── 03_docs/                   # Report, figures, final submission
│
├── 04_streamlit/              # Interactive dashboard
│   ├── pages/
│   └── gea-app.py
│
├── environment.yml
├── README.md
└── .gitignore
...
```

## Authors 
Adrian Rahimi, adrian.rahimi@tum.de, 03804483 <br>
Florian Wissel, florian.wissel@tum.de, 03816552 <br>
Hugo Salvador Gonzalo, ge62bel@mytum.de, 03780291 <br>
Thomas Göttle, thomas.goettle@tum.de, 03745674

