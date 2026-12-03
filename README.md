# Student Academic Performance & Attendance Analytics Hub

**Course:** Full Stack Development I (SC2036) — B.Tech Semester 3 Minor Project (CIA)  
**Connected Courses:** DBMS & Exploratory Data Analysis and Data Visualization (EDADV)  
**Student:** Yashfiya Shaikh (PRN: SCFU125080 · B.Tech CSE, 2nd Year, 3rd Semester)  
**Live Website:** `https://shaikhyashfiya.github.io/yashfiya-fsd1-integrated-project/`

## Project Overview
This website serves as the unified frontend showcase for the integrated minor project across **DBMS**, **EDADV**, and **FSD-I**. It presents the normalized relational database schema, executed SQL queries, and exploratory visual analysis of 500 student academic records without requiring any external backend server.

## Pages & Features
1. **Home (`index.html`):** Project title, problem statement, student details, and integrated 3-course architecture overview.
2. **Database (`database.html`):** Conceptual ER Diagram (`assets/er-diagram.png`), 4-table relational schema (PK & FK), interactive searchable/filterable student records table, and 6 SQL queries with Show/Hide output toggles.
3. **Analysis (`analysis.html`):** Dataset schema (500 rows × 9 columns), 4 interactive Chart.js visualizations with written insights, and a summary of key findings.
4. **JavaScript Interactivity (`script.js`):**
   - Live search and department dropdown filter on sample database records
   - Individual and bulk Show/Hide toggles for SQL query outputs
   - Metric switcher on the department comparison chart
   - Persistent Light / Dark theme toggle across all pages

## Folder Structure
```text
├── index.html
├── database.html
├── analysis.html
├── style.css
├── script.js
├── README.md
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

## Screenshots

### 1. Home Page (`index.html`)
![Home Page](assets/screenshot-home.png)

### 2. Database Page (`database.html`)
![Database Page](assets/screenshot-database.png)

### 3. Analysis Page (`analysis.html`)
![Analysis Page](assets/screenshot-analysis.png)
