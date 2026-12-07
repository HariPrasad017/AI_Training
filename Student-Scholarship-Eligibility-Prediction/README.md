# 🎓 Student Scholarship Eligibility Prediction & Recommendation System

An end-to-end Machine Learning and Business Intelligence solution built using **Google Colab**, **Google Sheets (Live Sync)**, and **Microsoft Power BI**. This project predicts student scholarship eligibility, categorizes applicant priority levels, and recommends targeted academic or skill-building interventions.

---

## 📌 1. Business Problem & Objective
Educational institutions evaluate hundreds of scholarship applicants across academic, technical, and extracurricular criteria. Manually screening applicants and identifying borderline students who need support is slow and inconsistent.

**Objectives:**
1. Predict whether a student is **Eligible** or **Not Eligible** for a scholarship using historical student performance data.
2. Assign **Priority Categories** (High, Medium, Low) based on eligibility probability.
3. Generate actionable **Scholarship Recommendations** to guide student mentorship and skill development.
4. Sync predictions directly from Google Colab to **Google Sheets** for live, zero-manual-export visualization in **Power BI Desktop**.

---

## 🏗️ 2. System Architecture & Anatomy of the Program

```text
Synthetic Student Dataset (Google Colab)
        │
        ▼
Data Preprocessing & Feature Scaling (80:20 Split, Zero Data Leakage)
        │
        ▼
Exploratory Data Analysis (Distributions, Boxplots & Correlation Heatmap)
        │
        ▼
ML Model Training & Evaluation (Logistic Regression vs. Random Forest)
        │
        ▼
Eligibility Prediction, Priority Scoring & Recommendations
        │
        ▼
Google Sheets Live Sync (gspread API) ──► Power BI Interactive Dashboard
