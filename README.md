# CareFlow: Clinical Pathway Process Mining

## Project Overview
CareFlow analyzes a sepsis event log to understand clinical activity patterns, patient pathways, and transitions between activities using process mining techniques.

## Dataset
- Dataset: Sepsis Event Log
- Processed event records: 15,190
- Patient cases: 1,049
- Clinical activities: 16

## Technologies Used
- Python
- Pandas
- PM4Py
- Matplotlib
- Power BI
- Git and GitHub

## Data Preparation
The data cleaning process identifies records with missing Case_ID values and creates a processed dataset for analysis. The original raw dataset is retained separately. Data quality decisions are documented in the project repository.

## Process Mining Analysis
The project examines:
- Clinical activity frequencies
- Transitions between consecutive activities
- Patient activity sequences
- Observed case durations
- Process variants and process flow visualizations

## Power BI Dashboard
The dashboard summarizes clinical activity frequencies, total event records, patient cases, and observed case duration.

## Important Note
The average observed case duration is approximately 683.62 hours. The distribution is highly skewed, so this metric requires further investigation before clinical interpretation.

## Repository Contents
The repository includes data preparation scripts, process mining scripts, analysis outputs, visualizations, processed data, and the Power BI dashboard.

## Disclaimer
This is a data analytics and process mining project. Findings describe patterns in the available event log and should not be interpreted as clinical recommendations.
