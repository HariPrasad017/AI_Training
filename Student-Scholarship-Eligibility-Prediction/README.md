# 🎓 Student Scholarship Eligibility Prediction & Recommendation System

An end-to-end Machine Learning and Business Intelligence solution built using **Google Colab**, **Google Sheets (Live Sync)**, and **Microsoft Power BI**. This system predicts student scholarship eligibility, classifies applicants into priority tiers, generates tailored skill-building recommendations, and synchronizes live predictions directly into an interactive Power BI dashboard without manual CSV exports.

---

## 📌 1. Business Problem & Objectives
Educational institutions evaluate hundreds of scholarship applicants across academic performance, technical skills, communication ability, and extracurricular involvement. Manual screening is time-consuming and often fails to identify borderline applicants who could qualify with targeted mentorship.

**Key Objectives:**
1. Predict whether a student is **Eligible** or **Not Eligible** for a scholarship using historical student data.
2. Calculate individual **Eligibility Probability** and **Not Eligible Probability** scores.
3. Classify students into **Priority Categories** (`High Priority`, `Medium Priority`, `Low Priority`).
4. Generate rule-based **Scholarship Recommendations** to address specific student weaknesses.
5. Automate live data synchronization from **Google Colab** to **Google Sheets** for one-click refresh in **Microsoft Power BI**.

---

## 🔄 2. Complete End-to-End Project Workflow

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    PHASE 1: GOOGLE COLAB (PYTHON & ML)                  │
├─────────────────────────────────────────────────────────────────────────┤
│  1. Data Generation & Loading                                           │
│     └─► 500+ Student Records (CGPA, Scores, Internships, Backlogs, etc.)│
│                                                                         │
│  2. Data Preprocessing (Zero Data Leakage)                              │
│     └─► Deduplication ──► Imputation ──► Label Encoding ──► 80:20 Split │
│         ──► StandardScaler (fit strictly on X_train)                    │
│                                                                         │
│  3. Exploratory Data Analysis (EDA)                                     │
│     └─► Target Distribution, Boxplots, Countplots & Correlation Heatmap │
│                                                                         │
│  4. Model Training & Selection                                          │
│     └─► Logistic Regression vs. Random Forest Classifier                │
│     └─► Evaluated on Accuracy, Precision, Recall & F1-Score             │
│     └─► Best Model Saved via Joblib (.joblib)                           │
│                                                                         │
│  5. Prediction, Priority Scoring & Prescriptive Rules                   │
│     └─► Probabilities ──► Priority_Category ──► Scholarship_Recommendation│
└───────────────────────────────────┬─────────────────────────────────────┘
                                    │
                                    ▼ (gspread API Live Push)
┌─────────────────────────────────────────────────────────────────────────┐
│                 PHASE 2: GOOGLE SHEETS (CLOUD SYNC LAYER)               │
├─────────────────────────────────────────────────────────────────────────┤
│  • Tab 1: Eligibility_Predictions  (Full predictions & recommendations) │
│  • Tab 2: Model_Performance        (Accuracy, Precision, Recall, F1)    │
│  • Tab 3: Feature_Importance       (Ranked ML feature weights)          │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    │
                                    ▼ (Live Web / Google Sheets Connector)
┌─────────────────────────────────────────────────────────────────────────┐
│             PHASE 3: MICROSOFT POWER BI (INTERACTIVE REPORT)            │
├─────────────────────────────────────────────────────────────────────────┤
│  • Page 1: Scholarship Overview (KPIs, Eligibility Split, CGPA Bins)    │
│  • Page 2: Priority & Risk Analysis (Scatter Plot, Skill Averages)      │
│  • Page 3: Recommendations & Drivers (Action Plan & Feature Importance) │
└─────────────────────────────────────────────────────────────────────────┘
```

### Detailed Step-by-Step Execution Flow:
* **Step 1 — Environment & Authentication:** Import core data science libraries and authenticate Google Colab with Google Drive/Sheets using `google.colab.auth` and `gspread`.
* **Step 2 — Dataset Creation & Inspection:** Generate a structured dataset of student applicants (`Student_ID`, `Gender`, `CGPA`, `Aptitude_Score`, `Technical_Score`, `Communication_Score`, `Internships`, `Projects`, `Backlogs`, `Training_Hours`, `Scholarship_Status`) and inspect data types, dimensions, and missing values.
* **Step 3 — Leak-Free Preprocessing:** Drop duplicates, fill missing numerical values with the median, encode categorical columns (`Gender_Encoded`, `Scholarship_Status_Encoded`), exclude `Student_ID` from input features, perform an **80:20 stratified train-test split**, and fit `StandardScaler` exclusively on `X_train`.
* **Step 4 — Exploratory Data Analysis:** Generate statistical plots comparing CGPA, technical scores, communication scores, internships, and training hours against scholarship eligibility, alongside a correlation heatmap.
* **Step 5 — Model Comparison & Selection:** Train **Logistic Regression** and **Random Forest Classifier**, evaluate them using Accuracy, Precision, Recall, F1-Score, and Confusion Matrices, select the top-performing model prioritizing **F1-Score and Recall**, and serialize it with `joblib`.
* **Step 6 — Scoring & Recommendation Engine:** Predict `Predicted_Scholarship_Status`, compute `Eligibility_Probability` and `Not_Eligible_Probability`, assign `Priority_Category`, and generate targeted `Scholarship_Recommendation` actions.
* **Step 7 — Live Google Sheets Export:** Programmatically write `Eligibility_Predictions`, `Model_Performance`, and `Feature_Importance` into a live Google Sheet so any change in Colab updates Power BI Desktop upon clicking **Refresh**.
* **Step 8 — Power BI Visualization:** Build a 3-page interactive dashboard with KPI cards, donut charts, clustered bar/column charts, scatter plots, tables, and slicers.

---

## 🤖 3. Master Prompt Used for This Project

The following structured prompt (defining **Role, Context, Constraints, 9-Section Task Breakdown, and Output Format**) was used to engineer and build the complete Google Colab workflow:

```text
Act as a Senior AI/ML Engineer and Data Analyst. Build a complete, beginner-friendly, executable Google Colab notebook titled "Student Scholarship Eligibility Prediction & Recommendation System" connected live to Google Sheets and Microsoft Power BI.

1. CONTEXT & BUSINESS OBJECTIVE
- Educational institutions need to evaluate scholarship applicants across academic, technical, and extracurricular criteria to identify eligible students and flag borderline applicants who require targeted support.
- End-to-End Architecture: Synthetic Student Dataset -> Google Colab (Data Cleaning, EDA, ML Modeling) -> Google Sheets Live Sync (gspread) -> 3-Page Interactive Microsoft Power BI Dashboard.

2. STRICT TECHNICAL CONSTRAINTS
- Use ONLY: Python, Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn (Logistic Regression & Random Forest Classifier only), Joblib, `google.colab.auth`, `google.auth`, and `gspread`.
- Do NOT use deep learning, neural networks, Flask/web apps, paid APIs, external databases, or complex sklearn pipelines.
- Write clean, modular, beginner-friendly Python code with clear comments and zero data leakage (split data 80:20 BEFORE fitting `StandardScaler`).
- Do NOT save or download local CSV files; push all outputs directly to Google Sheets so Power BI Desktop updates live upon clicking "Refresh".

3. TASK & NOTEBOOK STRUCTURE (9 SECTIONS)
- Section 1: Project Introduction (Markdown) — Business problem, objective, and live architecture.
- Section 2: Import Libraries & Google Sheets Authentication — Import required libraries and authenticate `gspread` using `google.colab.auth`.
- Section 3: Synthetic Dataset Generation & Inspection — Generate 500+ realistic student records (`np.random.seed(42)`) with columns: `Student_ID`, `Gender`, `CGPA`, `Aptitude_Score`, `Technical_Score`, `Communication_Score`, `Internships`, `Projects`, `Backlogs`, `Training_Hours`, and `Scholarship_Status` (`Eligible` / `Not Eligible`). Display `.head()`, `.shape`, `.info()`, and `.isnull().sum()`.
- Section 4: Data Preprocessing — Remove duplicates, impute missing values, encode categorical variables (`Gender_Encoded`, `Scholarship_Status_Encoded`), exclude `Student_ID` from features, perform an 80:20 stratified train-test split (`random_state=42`), and apply `StandardScaler` fit strictly on `X_train`.
- Section 5: Exploratory Data Analysis (EDA) — Plot `Scholarship_Status` distribution, CGPA/Technical/Communication scores vs. `Scholarship_Status`, Internships & Training Hours comparisons, and a Feature Correlation Heatmap.
- Section 6: Machine Learning Model Training & Selection — Train and compare Logistic Regression and Random Forest Classifier using Accuracy, Precision, Recall, and F1-Score. Programmatically select the better model prioritizing F1-Score and Recall, and save it using `joblib.dump()`.
- Section 7: Eligibility Prediction, Priority Scoring & Recommendations — Predict `Predicted_Scholarship_Status`, `Eligibility_Probability` (%), and `Not_Eligible_Probability` (%). Assign `Priority_Category` (`High Priority`, `Medium Priority`, `Low Priority`) and generate rule-based `Scholarship_Recommendation` actions based on student weaknesses.
- Section 8: Model Evaluation & Feature Importance — Display the Model Comparison Table, Classification Report, Confusion Matrix heatmap, and Feature Importance bar chart.
- Section 9: Live Export to Google Sheets — Create/open a Google Sheet and write three clean worksheets (`Eligibility_Predictions`, `Model_Performance`, and `Feature_Importance`) using `gspread`, printing the shareable Google Sheet URL.

4. OUTPUT FORMAT
- Deliverable 1: Complete, executable 9-section Google Colab notebook (`.ipynb`).
- Deliverable 2: Live Google Sheet with three synced tabs (`Eligibility_Predictions`, `Model_Performance`, `Feature_Importance`).
- Deliverable 3: A 3-page interactive Power BI Desktop dashboard (`Scholarship_Dashboard.pbix`) covering:
  - Page 1 (Scholarship Overview): Applicant KPI cards, Eligibility Split Donut Chart, CGPA Distribution Column Chart, Model Comparison Bar Chart, and Gender Slicer.
  - Page 2 (Priority & Risk Analysis): Priority Category Donut Chart, CGPA vs. Eligibility Probability Scatter Chart, Average Skill Scores by Priority Bar Chart, and Student Watchlist Table.
  - Page 3 (Recommendations & Drivers): Scholarship Recommendation Distribution, Top Feature Importance Bar Chart, and Student-Wise Action Plan Table.
```

### LLM Verification & Iterative Refinement:
* **Workflow Optimization:** Replaced manual CSV file downloads with direct **Google Sheets (`gspread`)** integration so Power BI Desktop refreshes dynamically without manual file handling.
* **Code & Metric Validation:** Verified train/test split proportions, ensured zero data leakage during feature scaling, confirmed confusion matrix outputs, and cross-checked Power BI visual counts against Colab summary tables.

---

## 🛠️ 4. List of Libraries Used

| Library | Version | Purpose in Project |
| :--- | :--- | :--- |
| **Pandas** | `2.x` | Data loading, cleaning, tabular manipulation, and structuring export DataFrames. |
| **NumPy** | `1.26+` / `2.x` | Numerical computations, synthetic dataset generation, and probability arrays. |
| **Matplotlib** | `3.8+` | Core plotting framework for rendering figures, subplots, and confusion matrices. |
| **Seaborn** | `0.13+` | Statistical visualizations including countplots, boxplots, and correlation heatmaps. |
| **Scikit-learn** | `1.4+` | Stratified splitting, `StandardScaler`, `LogisticRegression`, `RandomForestClassifier`, and evaluation metrics. |
| **Joblib** | `1.3+` | Serializing and saving the trained classifier (`best_scholarship_model.joblib`). |
| **gspread & google-auth** | `6.x` / `2.x` | Authenticating Google Colab and exporting live worksheets to Google Sheets. |

---

## 📈 5. Power BI Interactive Dashboard (`Scholarship_Dashboard.pbix`)

The Power BI report connects directly to the live Google Sheets tables (`Eligibility_Predictions`, `Model_Performance`, `Feature_Importance`) across **3 interactive pages**:

1. **Page 1 — Scholarship Overview:**
   * **KPI Cards:** Total Applicants, Eligible Students, Not Eligible Students.
   * **Visuals:** Scholarship Eligibility Split Donut Chart, Eligibility by CGPA (Binned) Column Chart, ML Model Performance Comparison Bar Chart, and interactive Gender Slicer.
2. **Page 2 — Priority & Risk Analysis:**
   * **Visuals:** Priority Category Donut Chart, CGPA vs. Eligibility Probability Scatter Chart, Average Technical/Aptitude/Communication Scores by Priority Bar Chart, and Student Priority Watchlist Table.
3. **Page 3 — Recommendations & Drivers:**
   * **Visuals:** Scholarship Recommendation Breakdown Bar Chart, Top ML Feature Importance Drivers Bar Chart, and Student-Wise Action Plan Table.

---

## 📂 6. Repository Structure

```text
Student-Scholarship-Eligibility-Prediction/
├── Student_Scholarship_Eligibility_Prediction.ipynb   # Complete 9-Section Google Colab Notebook
├── Scholarship_Dashboard.pbix                         # Power BI Desktop Report File
├── screenshots/                                       # Colab & Power BI Dashboard Screenshots
└── README.md                                          # Complete Workflow & Prompt Documentation
```

---

## 🚀 7. How to Reproduce & Run
1. Open `Student_Scholarship_Eligibility_Prediction.ipynb` in **Google Colab**.
2. Click **Runtime → Run all** and authorize Google Sheets access when prompted.
3. Copy the printed Google Sheet URL and ensure sharing is set to **Anyone with the link (Viewer)**.
4. Open `Scholarship_Dashboard.pbix` in **Power BI Desktop** and click **Home → Refresh** to load the latest predictions.

---

## 🔗 Acknowledgments
* Developed as part of the AI & Data Analytics training program at **Sarveshwar Academy** & **KIOT (Knowledge Institute of Technology)**.
