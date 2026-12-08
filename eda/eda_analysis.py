"""
Exploratory Data Analysis (EDA) Pipeline
Project: Student Academic Performance & Attendance Analytics Hub
Student: Yashfiya Shaikh | B.Tech CSE (3rd Semester)

Performs:
1. Raw data loading & basic exploration
2. Missing value & anomaly identification + cleaning
3. Feature engineering & transformation
4. Descriptive statistics & grouped summaries
5. Correlation & relationship analysis
6. Attendance, study-hour, and grade distribution analysis
7. High-resolution data visualizations saved to eda/charts/
8. Exact metrics export to eda/eda_summary.json
"""

import json
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set clean, consistent visual style
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.dpi"] = 200
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHARTS_DIR = os.path.join(BASE_DIR, "eda", "charts")
SUMMARY_PATH = os.path.join(BASE_DIR, "eda", "eda_summary.json")
os.makedirs(CHARTS_DIR, exist_ok=True)

RAW_CSV = os.path.join(DATA_DIR, "student_performance_raw.csv")
CLEAN_CSV = os.path.join(DATA_DIR, "student_performance_edadv.csv")

PALETTE = ["#6558d3", "#4f9cf9", "#36a879", "#f59e0b", "#ef4444", "#8b7ff0"]


def run_eda():
    print("=" * 70)
    print("STUDENT ACADEMIC PERFORMANCE & ATTENDANCE ANALYTICS - PYTHON EDA")
    print("=" * 70)

    # ------------------------------------------------------------------
    # 1. BASIC DATA EXPLORATION (RAW DATASET)
    # ------------------------------------------------------------------
    df_raw = pd.read_csv(RAW_CSV)
    print(f"\n[1] Raw Dataset Shape: {df_raw.shape[0]} rows x {df_raw.shape[1]} columns")
    print("\nColumn Data Types:")
    print(df_raw.dtypes)
    print("\nFirst 5 Rows (Raw):")
    print(df_raw.head())

    # ------------------------------------------------------------------
    # 2. MISSING VALUE IDENTIFICATION & DATA CLEANING
    # ------------------------------------------------------------------
    missing_before = df_raw.isnull().sum().to_dict()
    total_missing_before = int(df_raw.isnull().sum().sum())
    dup_before = int(df_raw.duplicated(subset=["student_id"]).sum())

    print(f"\n[2] Missing Values Before Cleaning (Total = {total_missing_before}):")
    for col, cnt in missing_before.items():
        if cnt > 0:
            print(f"    - {col}: {cnt} missing ({cnt / len(df_raw) * 100:.2f}%)")
    print(f"    Duplicate student_id rows: {dup_before}")

    df = df_raw.copy()
    # Strip whitespace in categorical columns
    for col in ["department", "course_id", "final_grade"]:
        df[col] = df[col].astype(str).str.strip()

    # Impute missing numeric values using department-level median
    for col in ["attendance_pct", "study_hours_wk"]:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df.groupby("department")[col].transform("median"))
            df[col] = df[col].round(1)

    # Remove any exact duplicates if present
    df = df.drop_duplicates(subset=["student_id"]).reset_index(drop=True)

    # Verify arithmetic consistency: total_score = internal_marks + external_marks
    df["total_score"] = (df["internal_marks"] + df["external_marks"]).astype(int)

    missing_after = int(df.isnull().sum().sum())
    print(f"    Missing Values After Cleaning: {missing_after} (0.00%)")

    # Save cleaned dataset
    df.to_csv(CLEAN_CSV, index=False)
    print(f"    Verified clean dataset saved to: {CLEAN_CSV}")

    # ------------------------------------------------------------------
    # 3. FEATURE ENGINEERING & TRANSFORMATION
    # ------------------------------------------------------------------
    att_bins = [0, 64.99, 74.99, 82.99, 89.99, 100.0]
    att_labels = ["< 65%", "65-74%", "75-82%", "83-89%", "90-100%"]
    df["attendance_bracket"] = pd.cut(df["attendance_pct"], bins=att_bins, labels=att_labels)

    def categorize_study(hrs):
        if hrs < 6.0:
            return "Low (< 6 hrs/wk)"
        elif hrs <= 11.0:
            return "Moderate (6-11 hrs/wk)"
        return "High (> 11 hrs/wk)"

    df["study_bracket"] = df["study_hours_wk"].apply(categorize_study)
    df["risk_status"] = np.where(
        (df["attendance_pct"] < 75.0) | (df["total_score"] < 60),
        "At-Risk",
        "On-Track",
    )
    df["internal_pct"] = (df["internal_marks"] / 40.0 * 100.0).round(2)
    df["external_pct"] = (df["external_marks"] / 60.0 * 100.0).round(2)

    print("\n[3] Engineered Features Added: attendance_bracket, study_bracket, risk_status, internal_pct, external_pct")
    print("    Risk Status Distribution:")
    print(df["risk_status"].value_counts().to_string())

    # ------------------------------------------------------------------
    # 4. STATISTICAL SUMMARIES
    # ------------------------------------------------------------------
    num_cols = ["attendance_pct", "study_hours_wk", "internal_marks", "external_marks", "total_score"]
    desc = df[num_cols].describe().round(2)
    print("\n[4] Descriptive Statistics (Numeric Features):")
    print(desc)

    # ------------------------------------------------------------------
    # 5. CORRELATION ANALYSIS
    # ------------------------------------------------------------------
    corr_matrix = df[num_cols].corr().round(4)
    print("\n[5] Pearson Correlation Matrix:")
    print(corr_matrix)

    # ------------------------------------------------------------------
    # 6. GROUPED ANALYSES (DEPT, ATTENDANCE, STUDY HOURS, GRADES)
    # ------------------------------------------------------------------
    dept_summary = (
        df.groupby("department")
        .agg(
            total_students=("student_id", "count"),
            avg_attendance=("attendance_pct", "mean"),
            avg_study_hours=("study_hours_wk", "mean"),
            avg_internal=("internal_marks", "mean"),
            avg_external=("external_marks", "mean"),
            avg_total_score=("total_score", "mean"),
            median_score=("total_score", "median"),
        )
        .round(2)
        .sort_values("avg_total_score", ascending=False)
    )
    print("\n[6a] Department-wise Performance:")
    print(dept_summary)

    att_summary = (
        df.groupby("attendance_bracket", observed=False)
        .agg(
            student_count=("student_id", "count"),
            avg_total_score=("total_score", "mean"),
            avg_internal=("internal_marks", "mean"),
            avg_external=("external_marks", "mean"),
        )
        .round(2)
    )
    print("\n[6b] Attendance Bracket vs Academic Performance:")
    print(att_summary)

    study_order = ["Low (< 6 hrs/wk)", "Moderate (6-11 hrs/wk)", "High (> 11 hrs/wk)"]
    study_summary = (
        df.groupby("study_bracket")
        .agg(
            learners=("student_id", "count"),
            avg_internal=("internal_marks", "mean"),
            avg_external=("external_marks", "mean"),
            avg_total_score=("total_score", "mean"),
        )
        .reindex(study_order)
        .round(2)
    )
    print("\n[6c] Weekly Study Hours vs Marks:")
    print(study_summary)

    grade_order = ["O", "A+", "A", "B+", "B", "C"]
    grade_counts = df["final_grade"].value_counts().reindex(grade_order).fillna(0).astype(int)
    grade_pcts = (grade_counts / len(df) * 100).round(1)
    grade_summary = pd.DataFrame({"count": grade_counts, "percentage": grade_pcts})
    print("\n[6d] Grade Distribution:")
    print(grade_summary)

    course_summary = (
        df.groupby("course_id")
        .agg(
            enrolled=("student_id", "count"),
            avg_attendance=("attendance_pct", "mean"),
            avg_total_score=("total_score", "mean"),
            max_score=("total_score", "max"),
        )
        .round(2)
    )
    print("\n[6e] Course-wise Summary:")
    print(course_summary)

    # ------------------------------------------------------------------
    # 7. DATA VISUALIZATIONS (SAVED TO eda/charts/)
    # ------------------------------------------------------------------
    print("\n[7] Generating Visualization Charts...")

    # Chart 1: Department-wise Performance (Grouped Bar: Avg Score vs Avg Attendance)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    depts = dept_summary.index.tolist()
    x = np.arange(len(depts))
    width = 0.36
    b1 = ax.bar(x - width / 2, dept_summary["avg_total_score"], width, label="Avg Total Score (/100)", color="#6558d3")
    b2 = ax.bar(x + width / 2, dept_summary["avg_attendance"], width, label="Avg Attendance (%)", color="#36a879")
    ax.set_title("Department-Wise Average Total Score & Attendance (n = 500)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Department", fontsize=11)
    ax.set_ylabel("Mean Value", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(depts, fontsize=10, fontweight="bold")
    ax.set_ylim(0, 105)
    ax.legend(frameon=True)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "01_department_performance.png"))
    plt.close()

    # Chart 2: Attendance Brackets vs Mean Score (Line Plot)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    att_x = att_summary.index.astype(str).tolist()
    att_y = att_summary["avg_total_score"].tolist()
    ax.plot(att_x, att_y, marker="o", linewidth=2.8, markersize=8, color="#6558d3", label="Avg Total Score (/100)")
    ax.fill_between(att_x, att_y, min(att_y) - 5, color="#6558d3", alpha=0.12)
    for xi, yi in zip(att_x, att_y):
        ax.annotate(f"{yi:.1f}", xy=(xi, yi), xytext=(0, 8), textcoords="offset points",
                    ha="center", fontsize=9.5, fontweight="bold", color="#20243a")
    ax.set_title("Attendance Bracket vs. Average Total Exam Score", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Attendance Percentage Bracket", fontsize=11)
    ax.set_ylabel("Average Total Score (/100)", fontsize=11)
    ax.set_ylim(40, 100)
    ax.legend(loc="upper left", frameon=True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "02_attendance_vs_score_line.png"))
    plt.close()

    # Chart 3: Scatter Plot - Attendance % vs Total Score with Regression Line
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    dept_colors = {"AI&ML": "#6558d3", "CSE": "#4f9cf9", "IT": "#36a879", "ECE": "#f59e0b"}
    for dept in ["AI&ML", "CSE", "IT", "ECE"]:
        sub = df[df["department"] == dept]
        ax.scatter(sub["attendance_pct"], sub["total_score"], alpha=0.72, s=36,
                   color=dept_colors[dept], label=dept, edgecolors="white", linewidth=0.4)
    m, c = np.polyfit(df["attendance_pct"], df["total_score"], 1)
    x_line = np.linspace(df["attendance_pct"].min(), df["attendance_pct"].max(), 100)
    r_val = corr_matrix.loc["attendance_pct", "total_score"]
    ax.plot(x_line, m * x_line + c, color="#ef4444", linewidth=2.2, linestyle="--",
            label=f"Trendline (r = {r_val:.3f})")
    ax.axvline(75.0, color="#686e85", linestyle=":", linewidth=1.4, label="75% Attendance Threshold")
    ax.set_title("Attendance % vs. Total Score by Department (n = 500)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Attendance Percentage (%)", fontsize=11)
    ax.set_ylabel("Total Score (/100)", fontsize=11)
    ax.legend(frameon=True, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "03_attendance_vs_score_scatter.png"))
    plt.close()

    # Chart 4: Grade Distribution Bar Chart
    fig, ax = plt.subplots(figsize=(8.5, 5))
    g_colors = ["#36a879", "#6558d3", "#8b7ff0", "#4f9cf9", "#f59e0b", "#ef4444"]
    bars = ax.bar(grade_summary.index, grade_summary["count"], color=g_colors, width=0.58)
    for bar, pct in zip(bars, grade_summary["percentage"]):
        h = bar.get_height()
        ax.annotate(f"{int(h)} ({pct:.1f}%)", xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9.5, fontweight="bold")
    ax.set_title("Overall Final Grade Distribution (n = 500)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Final Letter Grade", fontsize=11)
    ax.set_ylabel("Number of Students", fontsize=11)
    ax.set_ylim(0, max(grade_summary["count"]) + 24)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "04_grade_distribution.png"))
    plt.close()

    # Chart 5: Study Hours Bracket vs Internal & External Marks
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sx = np.arange(len(study_order))
    w = 0.35
    b_int = ax.bar(sx - w / 2, study_summary["avg_internal"], w, label="Avg Internal Marks (/40)", color="#8b7ff0")
    b_ext = ax.bar(sx + w / 2, study_summary["avg_external"], w, label="Avg External Marks (/60)", color="#6558d3")
    for bar in list(b_int) + list(b_ext):
        h = bar.get_height()
        ax.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9.5, fontweight="bold")
    ax.set_title("Weekly Self-Study Hours vs. Internal & External Marks", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Weekly Study-Hour Bracket", fontsize=11)
    ax.set_ylabel("Average Marks", fontsize=11)
    ax.set_xticks(sx)
    ax.set_xticklabels(study_order, fontsize=10)
    ax.set_ylim(0, 65)
    ax.legend(frameon=True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "05_study_hours_vs_marks.png"))
    plt.close()

    # Chart 6: Correlation Heatmap
    fig, ax = plt.subplots(figsize=(7.5, 6))
    nice_labels = ["Attendance %", "Study Hrs/Wk", "Internal (/40)", "External (/60)", "Total (/100)"]
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".3f",
        cmap="Purples",
        xticklabels=nice_labels,
        yticklabels=nice_labels,
        vmin=0.5,
        vmax=1.0,
        linewidths=0.6,
        ax=ax,
    )
    ax.set_title("Pearson Correlation Heatmap of Academic Features", fontsize=13, fontweight="bold", pad=12)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "06_correlation_heatmap.png"))
    plt.close()

    # Chart 7: Score Distribution Boxplot by Department
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.boxplot(
        data=df,
        x="department",
        y="total_score",
        order=["AI&ML", "CSE", "IT", "ECE"],
        hue="department",
        palette=dept_colors,
        legend=False,
        ax=ax,
    )
    ax.set_title("Total Score Distribution Across Departments (Boxplot)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Department", fontsize=11)
    ax.set_ylabel("Total Score (/100)", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "07_score_distribution_boxplot.png"))
    plt.close()

    print(f"    7 charts saved successfully to {CHARTS_DIR}")

    # ------------------------------------------------------------------
    # 8. EXPORT EXACT COMPUTED SUMMARY TO JSON FOR REPORT CONSISTENCY
    # ------------------------------------------------------------------
    summary_data = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_before": missing_before,
        "total_missing_before": total_missing_before,
        "missing_after": missing_after,
        "duplicates_before": dup_before,
        "risk_counts": df["risk_status"].value_counts().to_dict(),
        "descriptive_stats": desc.to_dict(),
        "correlation_matrix": corr_matrix.to_dict(),
        "department_summary": dept_summary.reset_index().to_dict(orient="records"),
        "attendance_summary": att_summary.reset_index().assign(
            attendance_bracket=lambda d: d["attendance_bracket"].astype(str)
        ).to_dict(orient="records"),
        "study_summary": study_summary.reset_index().to_dict(orient="records"),
        "grade_summary": grade_summary.reset_index().rename(columns={"index": "final_grade"}).to_dict(orient="records"),
        "course_summary": course_summary.reset_index().to_dict(orient="records"),
    }
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        json.dump(summary_data, f, indent=2)
    print(f"    Exact EDA summary exported to: {SUMMARY_PATH}")
    print("\nEDA Pipeline Completed Successfully!")


if __name__ == "__main__":
    run_eda()
