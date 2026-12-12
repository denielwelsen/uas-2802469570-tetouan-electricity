# Electricity Consumption Analysis and Forecasting in Tetouan City

**Student:** Deniel Welsen Ng  
**NIM:** 2802469570  
**Class:** LA18  
**Course:** Enterprise Analytics (ISYS6933003)

## Project Overview

This project analyzes electricity consumption across three distribution zones in Tetouan City, Morocco. It uses historical electricity consumption and weather observations to identify consumption patterns, forecast electricity demand **one hour ahead**, and develop monitoring recommendations for an assumed electricity distribution operator. The organizational context is an academic case scenario; this project does not claim a direct partnership with a specific operator.

The predictive target is the electricity consumption in each zone at time `t + 60 minutes`. Since each observation is recorded every 10 minutes, the target is constructed using a six-row forward shift. Historical consumption features use lags of 1, 2, 3, and 6 intervals (10, 20, 30, and 60 minutes).

## Data Pipeline

The project pipeline is illustrated below. The PNG uses the student-provided visual, and the accompanying `pipeline/data_pipeline.drawio` file is an editable draw.io recreation of the same six-stage flow.

![Tetouan City electricity consumption data pipeline](pipeline/data_pipeline.png)

## Dataset

- **Title:** Power Consumption of Tetouan City
- **Source:** UCI Machine Learning Repository — https://archive.ics.uci.edu/dataset/849/power+consumption+of+tetouan+city
- **DOI:** https://doi.org/10.24432/C5B034
- **License:** CC BY 4.0 (attribute the dataset creators and source when reusing the data)
- **Local workbook used:** `data/raw/tetouan_power_consumption.xlsx`
- **Workbook observations:** 52,416 rows and 9 columns, covering 1 January 2017 00:00 through 30 December 2017 23:50 at 10-minute intervals.

The UCI landing page reports 52,417 instances; the uploaded Excel workbook actually used in this project contains 52,416 rows. All reported analyses use the local workbook and document this difference rather than fabricating an additional row.

## Key Questions

1. How do electricity consumption patterns in Zones 1, 2, and 3 change over time?
2. Which zone has the highest average consumption and the largest consumption fluctuation?
3. How are weather variables associated with electricity consumption?
4. How accurately can machine learning models predict electricity consumption in each zone **60 minutes ahead**?
5. How can the forecasts support monitoring priorities and distribution planning?

## Forecasting Design

- **Forecast horizon:** 60 minutes ahead (`t + 6` rows).
- **Target variables:** one future consumption value for each of Zones 1, 2, and 3.
- **Historical lags:** 1, 2, 3, and 6 intervals for each zone.
- **Calendar predictors:** hour, day of week, month, and weekend indicator calculated for the forecast timestamp (`t + 60 minutes`).
- **Weather predictors:** weather observations available at the prediction origin (`t`). Actual weather at `t + 60` is not used because it is not known from this dataset at prediction time.
- **Models:** Linear Regression baseline and Random Forest Regressor, evaluated separately for each zone.
- **Data split:** chronological 70% training, 15% validation, and 15% testing, with a six-row purge gap between partitions to prevent the 60-minute-ahead target from crossing split boundaries.
- **Model selection:** lowest validation RMSE is used to select the model per zone; the test set remains held out until final evaluation.

### Predictive Results (Held-out Test Set)

| Zone | Model | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| Zone 1 | Linear Regression | 1,329.28 | 1,920.45 | 0.9182 |
| Zone 1 | Random Forest | 949.52 | 1,422.35 | 0.9551 |
| Zone 2 | Linear Regression | 1,032.16 | 1,539.45 | 0.9227 |
| Zone 2 | Random Forest | 694.37 | 1,026.10 | 0.9656 |
| Zone 3 | Linear Regression | 937.47 | 1,536.68 | 0.9276 |
| Zone 3 | Random Forest | 769.95 | 1,407.42 | 0.9393 |

Random Forest reduced test RMSE relative to Linear Regression by 25.94% in Zone 1, 33.35% in Zone 2, and 8.41% in Zone 3. These results apply to the held-out final-period test observations from 2017 and should not be interpreted as guaranteed performance in other years or locations.

## Repository Contents

- `notebook/2802469570_analysis.ipynb` — executable project notebook covering Steps 1–3, descriptive analytics, and predictive analytics for a 60-minute horizon.
- `data/raw/` — original uploaded workbook.
- `data/processed/` — cleaned base data, one-hour model-ready data, descriptive outputs, predictive metrics, predictions, feature importance, and split summary.
- `pipeline/data_pipeline.png` — updated pipeline diagram based on the image supplied by the student.
- `pipeline/data_pipeline.drawio` — editable draw.io recreation matching the supplied six-stage pipeline.
- `docs/Case_Description_Tetouan_60min_ID.docx` — updated Indonesian case description.
- `report/figures/` — descriptive and predictive charts. The full final report will be added after prescriptive analytics and dashboard development.
- `models/` — fitted Random Forest models selected per zone, saved for dashboard integration.
- `dashboard/app.py` — interactive Streamlit dashboard with date/zone filters and a historical-origin 60-minute forecast simulator.
- `dashboard/dashboard.html` — standalone interactive Plotly dashboard (loads Plotly from a CDN; internet is required to render charts).
- `dashboard/README.md` — local run and public deployment instructions.
- `dashboard/screenshots/` — add screenshots after running/deploying the dashboard.

## Run the Notebook

1. Clone or download this repository.
2. Install the packages listed in `requirements.txt`.
3. Open `notebook/2802469570_analysis.ipynb` in Jupyter Notebook or Google Colab, with the repository root as the working directory.
4. Select **Restart Kernel and Run All**.

The notebook uses relative file paths, so keep the folder structure unchanged.


## Run the Dashboard Locally

From the repository root:

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The dashboard reads the processed CSV outputs from `data/processed/` and the fitted Random Forest models from `models/`. Keep the repository folder structure unchanged. The forecast simulator uses a selected timestamp from the 2017 historical dataset; it is not a live forecast feed.

Alternatively, open `dashboard/dashboard.html` in a browser. This standalone dashboard uses Plotly from a CDN, so an internet connection is required. It can be hosted through GitHub Pages.

## Publish the Dashboard Publicly

For the Streamlit option, push the public repository to GitHub, open Streamlit Community Cloud, create an app from that repository, and set the main file to `dashboard/app.py`. After deployment, test the generated URL in an incognito/private browser window to confirm that the dashboard opens without requiring the viewer to sign in.

For the HTML option, enable GitHub Pages for the repository and configure the publishing source to the `dashboard/` folder if that option is available, or publish the file from a dedicated Pages branch. Share the public Pages URL in this README and in the final submission.

## AI Tool Disclosure

ChatGPT was used to support project planning, explain course concepts, draft and debug Python code, and improve written explanations. The student is responsible for checking the dataset, running the notebook, validating all results, revising the generated material, and understanding the submitted work. Example prompts included: (1) explain and design the project workflow based on the course guide; (2) inspect the uploaded dataset and propose justified preprocessing steps; and (3) explain the purpose and possible data-leakage risks of time-based lag features. The final analysis and interpretations must be verified against notebook outputs before submission.

## Project Status

- [x] Step 1 — Dataset and business case (draft)
- [x] Step 2 — Data pipeline design
- [x] Step 3 — Data preprocessing (60-minute forecasting horizon)
- [x] Step 4.1 — Descriptive analytics
- [x] Step 4.2 — Predictive analytics
- [x] Step 4.3 — Prescriptive analytics
- [x] Step 5 — Dashboard source files created (public deployment URL still needs to be added)
- [ ] Final report and presentation

> This README is a working version. Before submission, add the deployed public dashboard URL, final report file, and screenshots. Confirm that the public dashboard opens without a login.


## Step 4.3 — Prescriptive Analytics

The project applies a zone-specific high-consumption alert rule: a 60-minute-ahead Random Forest prediction above the zone's training-period 90th percentile triggers prioritized monitoring. Thresholds are calculated on training data only. In the held-out test period, 1,773 of 7,861 forecast timestamps (22.55%) had at least one zone alert. The analysis includes P85/P90/P95 what-if scenarios and threshold-stability checks across training, validation, and testing periods.

Important limitation: the dataset does not contain network capacity, outage, cost, or intervention data. Recommendations therefore support monitoring prioritization only; they do not claim to optimize grid dispatch or quantify avoided outages/cost savings.

Outputs: `data/processed/prescriptive_*.csv` and `report/figures/prescriptive_*.png`.
