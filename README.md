# Electricity Consumption Analysis and Forecasting in Tetouan City

**Student:** Deniel Welsen Ng  
**NIM:** 2802469570  
**Class:** LA18  
**Course:** Enterprise Analytics (ISYS6933003)  
**Repository:** [uas-2802469570-tetouan-electricity](https://github.com/denielwelsen/uas-2802469570-tetouan-electricity)

## Project Overview

This project analyzes electricity consumption across three distribution zones in Tetouan City, Morocco. Using historical electricity consumption and weather observations from 2017, the project identifies demand patterns, forecasts electricity consumption 60 minutes ahead, and develops monitoring recommendations that could support an electricity distribution planning team. The organization and stakeholder are presented as an academic business scenario; this project does not claim a partnership with a real electricity operator.

The project follows a business analytics workflow from data ingestion and preprocessing to descriptive, predictive, and prescriptive analytics. The results are presented in an interactive dashboard and a final report.

## Business Questions

1. How do electricity consumption patterns in Zones 1, 2, and 3 change over time?
2. Which zone has the highest average consumption and the largest consumption fluctuation?
3. How are weather variables associated with electricity consumption?
4. How accurately can machine learning models predict electricity consumption in each zone 60 minutes ahead?
5. How can the forecasts support monitoring priorities and distribution planning?

## Dataset

- **Dataset:** Power Consumption of Tetouan City
- **Source:** [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/849/power+consumption+of+tetouan+city)
- **DOI:** [10.24432/C5B034](https://doi.org/10.24432/C5B034)
- **License:** CC BY 4.0. Reuse requires appropriate attribution to the dataset creators and source.
- **Period:** 1 January 2017 to 30 December 2017
- **Sampling interval:** 10 minutes
- **Local workbook used:** `data/raw/tetouan_power_consumption.xlsx`
- **Workbook size:** 52,416 observations and 9 columns.

The UCI landing page reports 52,417 instances, while the workbook used for this project contains 52,416 rows. All project analyses use the supplied workbook, and this difference is disclosed rather than adding an unobserved record.

The dataset includes timestamp, temperature, humidity, wind speed, general diffuse flows, diffuse flows, and electricity consumption for Zones 1, 2, and 3.

## Data Pipeline

The pipeline consists of six stages: **data source → ingestion → storage → preprocessing → analytics and modeling → dashboard**. The project uses the public UCI dataset, Python and Pandas for data preparation, scikit-learn for model development, and a Plotly-based HTML dashboard for presentation.

![Tetouan City electricity consumption data pipeline](pipeline/data_pipeline.png)

The editable diagram is available at [`pipeline/data_pipeline.drawio`](pipeline/data_pipeline.drawio).

## Data Preparation and Forecasting Design

The supplied workbook was profiled for data types, missing values, duplicate records, timestamp consistency, and potential outliers. No missing values or duplicate rows were identified in the workbook. IQR-based outlier checks were performed; extreme observations were reviewed and retained where they could represent valid consumption or weather conditions rather than automatically deleted.

The forecasting design is:

- **Forecast horizon:** 60 minutes ahead (`t + 6` observations), because data is recorded every 10 minutes.
- **Targets:** future electricity consumption for each of the three zones.
- **Historical consumption features:** lags of 1, 2, 3, and 6 intervals (10, 20, 30, and 60 minutes) for each zone.
- **Calendar features:** forecast hour, day of week, month, and weekend indicator, calculated for the forecast timestamp (`t + 60 minutes`).
- **Weather features:** weather observations available at prediction time (`t`); actual weather at `t + 60` is not used as a predictor.
- **Models:** Linear Regression as the baseline and Random Forest Regressor as the stronger model, trained separately for each zone.
- **Data split:** chronological 70% training, 15% validation, and 15% testing, with a six-observation purge gap between partitions to reduce target overlap across split boundaries.
- **Model selection:** validation RMSE is used for model selection; the final test period is held out for evaluation.

## Key Results

### Descriptive Analytics

The descriptive analysis compares consumption across zones and examines hourly and monthly patterns, as well as associations between weather variables and electricity consumption. The dashboard provides interactive views of these patterns. Correlations are interpreted as associations, not evidence that weather variables cause changes in electricity demand.

### Predictive Analytics

The following metrics are from the held-out chronological test period. Lower MAE and RMSE indicate smaller prediction errors; higher R² indicates more variance explained by the model.

| Zone | Model | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| Zone 1 | Linear Regression | 1,329.28 | 1,920.45 | 0.9182 |
| Zone 1 | Random Forest Regressor | 949.52 | 1,422.35 | 0.9551 |
| Zone 2 | Linear Regression | 1,032.16 | 1,539.45 | 0.9227 |
| Zone 2 | Random Forest Regressor | 694.37 | 1,026.10 | 0.9656 |
| Zone 3 | Linear Regression | 937.47 | 1,536.68 | 0.9276 |
| Zone 3 | Random Forest Regressor | 769.95 | 1,407.42 | 0.9393 |

Random Forest reduced test RMSE relative to Linear Regression by **25.94% in Zone 1**, **33.35% in Zone 2**, and **8.41% in Zone 3**. These are retrospective results for the held-out period in this 2017 dataset; they are not a guarantee of performance in other periods or locations.

### Prescriptive Analytics

A zone-specific monitoring flag is raised when the 60-minute-ahead Random Forest forecast exceeds that zone's 90th-percentile consumption threshold calculated from the training period only. The threshold is a historical statistical reference, not a physical grid-capacity limit.

| Zone | Training P90 threshold | Test alert rate | Precision | Recall |
|---|---:|---:|---:|---:|
| Zone 1 | 42,856.92 | 3.05% | 94.58% | 82.85% |
| Zone 2 | 27,404.51 | 20.12% | 95.01% | 90.54% |
| Zone 3 | 27,824.44 | 3.63% | 87.72% | 86.21% |

Across the 7,861 test forecast timestamps, at least one zone was flagged at **1,773 timestamps (22.55%)**; two or more zones were flagged at 245 timestamps, and all three zones were flagged at 89 timestamps. These are forecast time points, not counts of distinct incidents or confirmed outages; adjacent alerts may belong to the same prolonged high-demand episode.

P85, P90, and P95 threshold scenarios were compared. The P90 rule is used as a consistent historical-tail monitoring heuristic, not as a proven optimal threshold. The share of actual observations above the training-derived P90 differs across the test period (Zone 1: 3.49%; Zone 2: 21.12%; Zone 3: 3.69%), indicating that the rule does not maintain a fixed 10% alert rate when the consumption distribution changes.

**Operational interpretation:** Zone 2 receives the highest monitoring attention under this retrospective rule because it has the largest test alert rate and a high recall. Zone 1 and Zone 3 use more targeted monitoring when forecasts exceed their respective thresholds.

**Important limitation:** the dataset does not include grid capacity, outage history, operational costs, or intervention outcomes. Therefore, the alert rule supports monitoring prioritization only; it does not prove grid overload, optimize electricity dispatch, or quantify avoided outages or cost savings.

## Dashboard

**Public interactive dashboard:** [Electricity Consumption Analytics — Tetouan City](https://denielwelsen.github.io/uas-2802469570-tetouan-electricity/dashboard/dashboard.html)

The standalone HTML dashboard is hosted using GitHub Pages. It includes zone and date filters, KPI cards, descriptive charts, predictive model evaluation, actual-versus-predicted views, feature importance, P90 monitoring results, and threshold scenarios. The HTML dashboard loads Plotly from a CDN, so an internet connection is required for its interactive charts.

The source files are in `dashboard/`:

- `dashboard/dashboard.html` — public standalone HTML dashboard.
- `dashboard/app.py` — Streamlit implementation for local use or separate deployment.
- `dashboard/README.md` — dashboard-specific instructions, if included in the repository.
- `dashboard/screenshots/` — dashboard screenshots, if included in the repository.

The GitHub Pages dashboard is a static HTML application; it does not run the Streamlit Python app.

## Repository Structure

```text
uas-2802469570-tetouan-electricity/
├── README.md
├── requirements.txt
├── report/
│   ├── Report_2802469570_Deniel_Welsen_Ng.pdf
│   ├── Report_2802469570_Deniel_Welsen_Ng.docx
│   └── figures/
├── notebook/
│   └── 2802469570_analysis.ipynb
├── dashboard/
│   ├── app.py
│   ├── dashboard.html
│   └── screenshots/
├── data/
│   ├── raw/
│   └── processed/
├── models/
├── pipeline/
│   ├── data_pipeline.png
│   └── data_pipeline.drawio
└── docs/
```

The report files should be placed in `report/` using the exact filenames shown above. The notebook and report figures are kept in their respective folders; processed data and trained model files support reproducibility and dashboard functionality.

## Final Report

- [Final report (PDF)](report/Report_2802469570_Deniel_Welsen_Ng.pdf)
- [Editable final report (DOCX)](report/Report_2802469570_Deniel_Welsen_Ng.docx)

Use the PDF as the main report for submission. The DOCX is provided as an editable copy.

## Run the Notebook

1. Clone or download this repository.
2. Use Python with Jupyter Notebook or JupyterLab installed.
3. From the repository root, install the notebook dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Open `notebook/2802469570_analysis.ipynb`.
5. Run **Restart Kernel and Run All** from top to bottom.

The notebook uses relative paths and expects the repository folder structure to remain unchanged. Running from the repository root is recommended. The notebook includes the analysis steps and saved outputs; rerunning it may regenerate processed data, evaluation tables, charts, and model files.

## Run the Dashboard Locally

To open the standalone dashboard, open `dashboard/dashboard.html` in a browser. An internet connection is required to load Plotly from the CDN.

The Streamlit implementation can be run separately when its Streamlit and Plotly dependencies are installed:

```bash
streamlit run dashboard/app.py
```

The public GitHub Pages link above serves the HTML dashboard, not the Streamlit app.

## AI Tool Disclosure

ChatGPT was used to support project planning, interpretation of course concepts, drafting and debugging code, and improving written explanations. AI assistance was used as a support tool; the student remains responsible for reviewing the code, rerunning the notebook, verifying the data and results, checking the report, and understanding the submitted analysis. The project is an academic case study and does not represent a verified operational deployment with an electricity utility.

## References

- UCI Machine Learning Repository. (n.d.). *Power consumption of Tetouan City*. https://doi.org/10.24432/C5B034
- Dataset license: Creative Commons Attribution 4.0 International (CC BY 4.0).
