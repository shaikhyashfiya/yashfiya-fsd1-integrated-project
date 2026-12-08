# Student Academic Performance & Attendance Analytics Hub

**Course:** Full Stack Development I (SC2036) — B.Tech Semester 3 Minor Project (CIA)  
**Connected Courses:** DBMS & Exploratory Data Analysis and Data Visualization (EDADV)  
**Student:** Yashfiya Shaikh (PRN: SCFU125080 · B.Tech CSE, 2nd Year, 3rd Semester)  
**Live Website:** https://shaikhyashfiya.github.io/yashfiya-fsd1-integrated-project/

> **Synthetic Data Disclosure:** The 500-student dataset (`data/student_performance_edadv.csv`) is **100% synthetic**, generated reproducibly (`seed = 42`) to model realistic undergraduate attendance, study habits, and exam scores while preserving student privacy.

## Project Overview
This project unifies **DBMS**, **EDADV**, and **FSD-I** into one consistent analytics hub:
1. **DBMS:** Normalized 4-table relational schema (3NF), ER diagram, interactive sample records, and 6 SQL queries.
2. **EDADV (Python EDA):** Reproducible 500-row dataset, missing-value cleaning, feature engineering, descriptive & correlation analysis, 7 high-resolution Matplotlib/Seaborn charts, an executed Jupyter Notebook, and a complete 10-section PDF Report (`report/Final_EDA_Report.pdf`).
3. **FSD-I:** Responsive multi-page frontend (`index.html`, `database.html`, `analysis.html`) with Chart.js visualizations, live table search/filtering, SQL output toggles, and persistent dark mode.

## Pages & Features
1. **Home (`index.html`):** Project title, problem statement, student metadata, and 3-course architecture overview.
2. **Database (`database.html`):** Conceptual ER Diagram (`assets/er-diagram.png`), 4-table relational schema (PK & FK), searchable/filterable student records table, and 6 SQL queries with Show/Hide output toggles.
3. **Analysis (`analysis.html`):** Dataset schema (500 rows × 9 columns), downloadable CSV & PDF report links, 4 interactive Chart.js visualizations with written insights, and summary of key findings.
4. **Python EDA (`eda/` & `report/`):**
   - `eda/generate_dataset.py` — Reproducible 500-row synthetic dataset generator (`data/student_performance_raw.csv` & `data/student_performance_edadv.csv`).
   - `eda/eda_analysis.py` — Full Pandas & NumPy EDA pipeline generating 7 PNG charts (`eda/charts/`) and `eda/eda_summary.json`.
   - `eda/Student_Academic_Performance_EDA.ipynb` — Executed Jupyter Notebook with code, outputs, and embedded plots.
   - `eda/generate_report.py` — Generates the 10-section `report/Final_EDA_Report.pdf`.

## Folder Structure
```text
├── index.html
├── database.html
├── analysis.html
├── style.css
├── script.js
├── requirements.txt
├── README.md
├── data/
│   ├── student_performance_edadv.csv       # Clean 500-row dataset (0% missing)
│   └── student_performance_raw.csv         # Raw dataset before cleaning (14 missing values)
├── eda/
│   ├── generate_dataset.py
│   ├── eda_analysis.py
│   ├── build_notebook.py
│   ├── generate_report.py
│   ├── Student_Academic_Performance_EDA.ipynb
│   ├── eda_summary.json
│   └── charts/                             # 7 high-resolution EDA PNG plots
├── report/
│   └── Final_EDA_Report.pdf                # Complete 10-section Final EDA Report
├── assets/
│   ├── er-diagram.png
│   ├── screenshot-home.png
│   ├── screenshot-database.png
│   └── screenshot-analysis.png
├── extras/
│   ├── schema_and_queries.sql
│   └── student_performance_sample.csv
└── submission_doc/
    ├── Yashfiya_FSD1_Submission_Document.pdf
    └── Yashfiya_FSD1_Submission_Document.docx
```

## How to Run the Python EDA Locally
```bash
pip install -r requirements.txt
python eda/generate_dataset.py
python eda/eda_analysis.py
python eda/build_notebook.py
python eda/generate_report.py
```

## Key Findings (n = 500)
- **Attendance & Score Correlation:** Strong positive correlation (`r = 0.944`); students in the 90–100% bracket average **87.3** marks vs. **45.7** below 65%.
- **Self-Study Impact:** High-study learners (`>11 hrs/wk`, n = 154) average **86.0** marks vs. **61.4** for low-study learners (`<6 hrs/wk`, n = 115).
- **Department Benchmarks:** AI&ML (**78.4**) and CSE (**76.5**) lead in mean score, followed by IT (**72.8**) and ECE (**70.4**).
- **Grade Distribution:** 69.2% of students earned Grade A or above (`O`: 68, `A+`: 142, `A`: 136), while 3.6% (`C`: 18) need remedial support.

## Screenshots

### 1. Home Page (`index.html`)
![Home Page](assets/screenshot-home.png)

### 2. Database Page (`database.html`)
![Database Page](assets/screenshot-database.png)

### 3. Analysis Page (`analysis.html`)
![Analysis Page](assets/screenshot-analysis.png)
