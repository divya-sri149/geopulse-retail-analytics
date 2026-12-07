# GeoPulse Retail Analytics
@"
# GeoPulse: Hyper-Local Retail Mobility Analytics

## Project Overview
**GeoPulse** is a Python-based retail mobility analytics platform designed to measure and understand customer movement across physical store locations. By tracking **customer footfall** (visit volume) and **dwell time** (duration of stay) across four retail categories—**Apparel**, **Electronics**, **Grocery**, and **Dining**—GeoPulse transforms raw location logs into clear operational insights for staff scheduling, peak-hour management, and targeted store promotions.

---

## Key Objectives
- **Simulate Realistic Retail Mobility Data:** Generate store-level footfall and dwell-time logs across four retail categories with spatial GPS coordinates and hourly traffic patterns.
- **Build an Automated Data Cleaning & Feature Engineering Pipeline:** Eliminate duplicates, missing values (`NaN`), and sensor anomalies while deriving business-ready time features (`day_of_week`, `is_weekend`, peak time slots).
- **Uncover Actionable Mobility Insights (EDA):** Analyze weekday vs. weekend traffic shifts, peak operating hours, and category-specific customer dwell times to support retail decisions.

---

## What We Have Done (Weeks 1–2)

### Week 1: Project Setup & Synthetic Mobility Data Generation
- Set up the local workspace (`C:\GeoPulse`) with **Python 3.11**, installed core libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`), and initialized Git version control.
- Developed `src/generate_data.py` to generate hyper-local retail logs containing store IDs, store names, retail categories, GPS coordinates (`latitude`, `longitude`), timestamps, hourly footfall counts, and dwell time in minutes (`data/raw_mobility_data.csv`).

### Week 2: Data Cleaning, Feature Engineering & Exploratory Analysis
- Built `src/data_cleaner.py` to validate raw logs—dropping duplicate records, handling missing values, removing invalid coordinates or negative metrics, and engineering time-based features (`day_of_week`, `is_weekend`, and Morning/Afternoon/Evening Peak windows) into `data/cleaned_mobility_data.csv`.
- Created `src/analyzer.py` to perform Exploratory Data Analysis (EDA), compare store and category performance, measure weekday vs. weekend traffic surges, and save visual analytical charts into `reports/`.

---

## Project Structure (Weeks 1–2)

```text
GeoPulse/
├── data/
│   ├── raw_mobility_data.csv
│   └── cleaned_mobility_data.csv
├── reports/
│   └── *.png
├── src/
│   ├── generate_data.py
│   ├── data_cleaner.py
│   └── analyzer.py
└── README.md