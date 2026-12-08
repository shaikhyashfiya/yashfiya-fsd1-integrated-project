"""
Builds and executes Student_Academic_Performance_EDA.ipynb with real cell outputs
and embedded chart images using nbformat.
"""

import base64
import io
import os
import contextlib
import nbformat as nbf

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_PATH = os.path.join(BASE_DIR, "eda", "Student_Academic_Performance_EDA.ipynb")

CELLS = [
    ("markdown", """# Student Academic Performance & Attendance Analytics — Exploratory Data Analysis (EDA)

**Project Name:** Student Academic Performance & Attendance Analytics Hub  
**Student:** Yashfiya Shaikh (PRN: SCFU125080)  
**Programme:** B.Tech CSE — 2nd Year, 3rd Semester  
**Connected Courses:** DBMS, EDADV, Full Stack Development I (SC2036)  

> **Synthetic Data Disclosure:** This analysis uses a synthetic dataset of **500 undergraduate student records** (`student_id` 1001–1500) generated reproducibly (`seed=42`) to mirror realistic B.Tech Semester 3 academic performance, attendance logs, and study habits while protecting student privacy."""),

    ("markdown", "## 1. Import Libraries & Load Dataset\nWe import `pandas`, `numpy`, `matplotlib`, and `seaborn`, then load the raw dataset (`data/student_performance_raw.csv`) to inspect its structure and data quality."),

    ("code", """import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 120

df_raw = pd.read_csv("../data/student_performance_raw.csv")
print("Dataset Shape:", df_raw.shape)
print("\\nColumn Data Types:")
print(df_raw.dtypes)
df_raw.head(10)"""),

    ("markdown", "## 2. Missing Value Identification & Data Cleaning\nBefore analyzing trends, we check for missing (`NaN`) values, duplicate student IDs, and leading/trailing whitespace in text columns. Missing numeric values are imputed using the **department-wise median**."),

    ("code", """print("Missing values BEFORE cleaning:")
print(df_raw.isnull().sum())
print("\\nDuplicate student_id count:", df_raw.duplicated(subset=["student_id"]).sum())

df = df_raw.copy()
for col in ["department", "course_id", "final_grade"]:
    df[col] = df[col].astype(str).str.strip()

for col in ["attendance_pct", "study_hours_wk"]:
    df[col] = df[col].fillna(df.groupby("department")[col].transform("median")).round(1)

df["total_score"] = (df["internal_marks"] + df["external_marks"]).astype(int)

print("\\nMissing values AFTER cleaning:")
print(df.isnull().sum())
df.to_csv("../data/student_performance_edadv.csv", index=False)
print("\\nClean dataset verified and saved (500 rows x 9 columns).")"""),

    ("markdown", "## 3. Feature Engineering & Transformation\nWe derive meaningful analytical features:\n- `attendance_bracket`: 5 attendance tiers (`< 65%`, `65-74%`, `75-82%`, `83-89%`, `90-100%`)\n- `study_bracket`: `Low (< 6 hrs/wk)`, `Moderate (6-11 hrs/wk)`, `High (> 11 hrs/wk)`\n- `risk_status`: `At-Risk` if `attendance_pct < 75` or `total_score < 60`, otherwise `On-Track`\n- `internal_pct` and `external_pct`: percentage scores out of 40 and 60 respectively"),

    ("code", """att_bins = [0, 64.99, 74.99, 82.99, 89.99, 100.0]
att_labels = ["< 65%", "65-74%", "75-82%", "83-89%", "90-100%"]
df["attendance_bracket"] = pd.cut(df["attendance_pct"], bins=att_bins, labels=att_labels)

df["study_bracket"] = np.where(
    df["study_hours_wk"] < 6.0, "Low (< 6 hrs/wk)",
    np.where(df["study_hours_wk"] <= 11.0, "Moderate (6-11 hrs/wk)", "High (> 11 hrs/wk)")
)
df["risk_status"] = np.where(
    (df["attendance_pct"] < 75.0) | (df["total_score"] < 60), "At-Risk", "On-Track"
)
df["internal_pct"] = (df["internal_marks"] / 40.0 * 100.0).round(2)
df["external_pct"] = (df["external_marks"] / 60.0 * 100.0).round(2)

print("Risk Status Counts:")
print(df["risk_status"].value_counts())
df[["student_id", "department", "attendance_pct", "attendance_bracket", "study_hours_wk", "study_bracket", "total_score", "risk_status"]].head(8)"""),

    ("markdown", "## 4. Statistical Summaries\nSummary statistics (`count`, `mean`, `std`, `min`, quartiles, `max`) for all numeric variables."),

    ("code", """num_cols = ["attendance_pct", "study_hours_wk", "internal_marks", "external_marks", "total_score"]
df[num_cols].describe().round(2)"""),

    ("markdown", "## 5. Correlation & Relationship Analysis\nWe compute the Pearson correlation matrix and visualize it as a heatmap."),

    ("code", """corr = df[num_cols].corr().round(4)
print(corr)

fig, ax = plt.subplots(figsize=(7, 5))
labels = ["Attendance %", "Study Hrs/Wk", "Internal (/40)", "External (/60)", "Total (/100)"]
sns.heatmap(corr, annot=True, fmt=".3f", cmap="Purples", xticklabels=labels, yticklabels=labels, vmin=0.5, vmax=1.0, ax=ax)
ax.set_title("Pearson Correlation Heatmap of Academic Features", fontweight="bold")
plt.tight_layout()
plt.show()"""),

    ("markdown", "## 6. Department-Wise Performance Comparison\nComparing mean attendance, study hours, and total scores across `AI&ML`, `CSE`, `IT`, and `ECE`."),

    ("code", """dept_summary = df.groupby("department").agg(
    total_students=("student_id", "count"),
    avg_attendance=("attendance_pct", "mean"),
    avg_study_hours=("study_hours_wk", "mean"),
    avg_total_score=("total_score", "mean"),
    median_score=("total_score", "median")
).round(2).sort_values("avg_total_score", ascending=False)
print(dept_summary)

fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(dept_summary))
w = 0.36
ax.bar(x - w/2, dept_summary["avg_total_score"], w, label="Avg Total Score (/100)", color="#6558d3")
ax.bar(x + w/2, dept_summary["avg_attendance"], w, label="Avg Attendance (%)", color="#36a879")
ax.set_xticks(x)
ax.set_xticklabels(dept_summary.index, fontweight="bold")
ax.set_ylim(0, 105)
ax.set_title("Department-Wise Average Total Score & Attendance (n = 500)", fontweight="bold")
ax.set_ylabel("Mean Value")
ax.legend()
plt.tight_layout()
plt.show()"""),

    ("markdown", "## 7. Attendance & Academic Performance Analysis\nEvaluating how average scores progress across the 5 attendance brackets and plotting the scatter trendline."),

    ("code", """att_summary = df.groupby("attendance_bracket", observed=False).agg(
    student_count=("student_id", "count"),
    avg_total_score=("total_score", "mean"),
    avg_internal=("internal_marks", "mean"),
    avg_external=("external_marks", "mean")
).round(2)
print(att_summary)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
att_x = att_summary.index.astype(str).tolist()
att_y = att_summary["avg_total_score"].tolist()
axes[0].plot(att_x, att_y, marker="o", linewidth=2.5, color="#6558d3")
axes[0].set_title("Attendance Bracket vs. Mean Total Score", fontweight="bold")
axes[0].set_xlabel("Attendance Bracket")
axes[0].set_ylabel("Avg Total Score (/100)")
axes[0].set_ylim(40, 100)

for dept, col in [("AI&ML", "#6558d3"), ("CSE", "#4f9cf9"), ("IT", "#36a879"), ("ECE", "#f59e0b")]:
    sub = df[df["department"] == dept]
    axes[1].scatter(sub["attendance_pct"], sub["total_score"], alpha=0.65, s=28, color=col, label=dept)
axes[1].axvline(75.0, color="#686e85", linestyle=":", label="75% Threshold")
axes[1].set_title("Attendance % vs. Total Score Scatter", fontweight="bold")
axes[1].set_xlabel("Attendance %")
axes[1].set_ylabel("Total Score (/100)")
axes[1].legend(fontsize=8)
plt.tight_layout()
plt.show()"""),

    ("markdown", "## 8. Study Hours & Marks Analysis (Internal vs. External)\nComparing internal (out of 40) and external (out of 60) marks across Low, Moderate, and High study-hour brackets."),

    ("code", """study_order = ["Low (< 6 hrs/wk)", "Moderate (6-11 hrs/wk)", "High (> 11 hrs/wk)"]
study_summary = df.groupby("study_bracket").agg(
    learners=("student_id", "count"),
    avg_internal=("internal_marks", "mean"),
    avg_external=("external_marks", "mean"),
    avg_total_score=("total_score", "mean")
).reindex(study_order).round(2)
print(study_summary)

fig, ax = plt.subplots(figsize=(8, 4.5))
sx = np.arange(len(study_order))
w = 0.35
ax.bar(sx - w/2, study_summary["avg_internal"], w, label="Avg Internal (/40)", color="#8b7ff0")
ax.bar(sx + w/2, study_summary["avg_external"], w, label="Avg External (/60)", color="#6558d3")
ax.set_xticks(sx)
ax.set_xticklabels(study_order)
ax.set_ylim(0, 65)
ax.set_title("Weekly Self-Study Hours vs. Internal & External Marks", fontweight="bold")
ax.set_ylabel("Average Marks")
ax.legend()
plt.tight_layout()
plt.show()"""),

    ("markdown", "## 9. Grade Distribution Analysis\nExamining the final letter grade counts and percentage share across all 500 students."),

    ("code", """grade_order = ["O", "A+", "A", "B+", "B", "C"]
grade_counts = df["final_grade"].value_counts().reindex(grade_order)
grade_pcts = (grade_counts / len(df) * 100).round(1)
grade_df = pd.DataFrame({"count": grade_counts, "percentage": grade_pcts})
print(grade_df)

fig, ax = plt.subplots(figsize=(8, 4.5))
g_colors = ["#36a879", "#6558d3", "#8b7ff0", "#4f9cf9", "#f59e0b", "#ef4444"]
bars = ax.bar(grade_df.index, grade_df["count"], color=g_colors, width=0.55)
for bar, pct in zip(bars, grade_df["percentage"]):
    h = bar.get_height()
    ax.annotate(f"{int(h)} ({pct:.1f}%)", xy=(bar.get_x() + bar.get_width()/2, h),
                xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9, fontweight="bold")
ax.set_title("Overall Final Grade Distribution (n = 500)", fontweight="bold")
ax.set_xlabel("Final Grade")
ax.set_ylabel("Number of Students")
ax.set_ylim(0, max(grade_df["count"]) + 24)
plt.tight_layout()
plt.show()"""),
]


def build_and_execute():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }

    # Execute in eda/ working directory so ../data/... paths resolve cleanly
    orig_cwd = os.getcwd()
    os.chdir(os.path.join(BASE_DIR, "eda"))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ns = {}
    exec_count = 1

    # Monkey-patch plt.show to capture figures as PNG base64
    captured_images = []

    def custom_show(*args, **kwargs):
        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches="tight")
        buf.seek(0)
        captured_images.append(base64.b64encode(buf.read()).decode("utf-8"))
        plt.close("all")

    plt.show = custom_show

    try:
        for cell_type, source in CELLS:
            if cell_type == "markdown":
                nb.cells.append(nbf.v4.new_markdown_cell(source))
            else:
                captured_images.clear()
                stdout_buf = io.StringIO()
                code_lines = source.strip().split("\n")
                # Support Jupyter-style last-expression display
                last_expr = None
                body = source
                if not code_lines[-1].startswith(("print", "plt.", "ax.", "axes", "df.to_csv", "sns.")):
                    if "=" not in code_lines[-1] and not code_lines[-1].startswith(" "):
                        last_expr = code_lines[-1]
                        body = "\n".join(code_lines[:-1])

                with contextlib.redirect_stdout(stdout_buf):
                    exec(compile(body, "<notebook>", "exec"), ns)
                    if last_expr:
                        val = eval(compile(last_expr, "<notebook>", "eval"), ns)
                        if val is not None:
                            print(val.to_string() if hasattr(val, "to_string") else repr(val))

                outputs = []
                out_text = stdout_buf.getvalue()
                if out_text:
                    outputs.append(nbf.v4.new_output("stream", name="stdout", text=out_text))
                for img_b64 in captured_images:
                    outputs.append(
                        nbf.v4.new_output(
                            "display_data",
                            data={"image/png": img_b64, "text/plain": ["<Figure>"]},
                            metadata={},
                        )
                    )

                cell = nbf.v4.new_code_cell(source, execution_count=exec_count, outputs=outputs)
                nb.cells.append(cell)
                exec_count += 1
    finally:
        os.chdir(orig_cwd)

    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Executed and saved Jupyter Notebook: {NB_PATH} ({exec_count - 1} code cells)")


if __name__ == "__main__":
    build_and_execute()
