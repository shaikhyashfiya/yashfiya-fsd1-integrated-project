"""
Synthetic Dataset Generator for Student Academic Performance & Attendance Analytics Hub.

Generates a reproducible 500-row synthetic dataset (student_id 1001 to 1500) that is
100% consistent with the existing FSD-I website, DBMS schema, and sample records.
Also produces a raw version with controlled missing/anomalous values to demonstrate
real-world data cleaning and preprocessing in the EDA pipeline.
"""

import os
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Exact first 10 records from extras/student_performance_sample.csv and database.html
SAMPLE_ROWS = [
    (1001, "CSE", "SC2034", 95.0, 14.5, 38, 56, 94, "O"),
    (1002, "AI&ML", "SC2035", 97.5, 16.0, 39, 57, 96, "O"),
    (1003, "CSE", "SC2036", 84.0, 9.5, 32, 47, 79, "A"),
    (1004, "IT", "SC2035", 68.0, 4.5, 24, 34, 58, "C"),
    (1005, "AI&ML", "SC2036", 93.0, 13.0, 37, 55, 92, "O"),
    (1006, "IT", "SC2034", 82.5, 8.0, 30, 45, 75, "A"),
    (1007, "AI&ML", "SC2034", 90.0, 12.5, 35, 52, 87, "A+"),
    (1008, "ECE", "SC2034", 62.5, 3.5, 22, 32, 54, "C"),
    (1009, "ECE", "SC2035", 86.0, 10.0, 33, 48, 81, "A+"),
    (1010, "CSE", "SC2036", 71.5, 5.5, 26, 38, 64, "B"),
]

# Target grade counts across all 500 students (matching database.html & script.js)
GRADE_TARGETS = {"O": 68, "A+": 142, "A": 136, "B+": 94, "B": 42, "C": 18}
GRADE_RANGES = {
    "O": (90, 95),   # Capped below course maxes (94/96/92) per course later
    "A+": (80, 89),
    "A": (72, 79),
    "B+": (65, 71),
    "B": (60, 64),
    "C": (42, 59),
}

# Target department counts across all 500 students
DEPT_TARGETS = {"AI&ML": 135, "CSE": 165, "IT": 110, "ECE": 90}
DEPT_MEAN_ATT = {"AI&ML": 86.4, "CSE": 84.9, "IT": 81.7, "ECE": 79.5}
DEPT_MEAN_SCORE = {"AI&ML": 78.2, "CSE": 76.5, "IT": 72.8, "ECE": 70.4}

# Target study-hour bracket counts across all 500 students
STUDY_TARGETS = {"Low": 115, "Moderate": 230, "High": 155}

COURSES = ["SC2034", "SC2035", "SC2036"]
COURSE_MAX = {"SC2034": 93, "SC2035": 95, "SC2036": 91}  # Keep 1001, 1002, 1005 as unique top scorers


def assign_grade(score: int) -> str:
    if score >= 90:
        return "O"
    elif score >= 80:
        return "A+"
    elif score >= 72:
        return "A"
    elif score >= 65:
        return "B+"
    elif score >= 60:
        return "B"
    return "C"


def build_clean_dataset() -> pd.DataFrame:
    # Remaining counts after the 10 sample rows
    rem_dept = DEPT_TARGETS.copy()
    rem_grade = GRADE_TARGETS.copy()
    rem_study = STUDY_TARGETS.copy()

    for row in SAMPLE_ROWS:
        _, dept, _, _, hrs, _, _, _, grade = row
        rem_dept[dept] -= 1
        rem_grade[grade] -= 1
        if hrs < 6.0:
            rem_study["Low"] -= 1
        elif hrs <= 11.0:
            rem_study["Moderate"] -= 1
        else:
            rem_study["High"] -= 1

    # Build exact pool of departments, grades, and study brackets for rows 1011..1500
    depts = []
    for d, cnt in rem_dept.items():
        depts.extend([d] * cnt)
    rng.shuffle(depts)

    grades = []
    for g, cnt in rem_grade.items():
        grades.extend([g] * cnt)
    rng.shuffle(grades)

    # Sort grades roughly with department performance so dept means align naturally
    dept_order = {"AI&ML": 0, "CSE": 1, "IT": 2, "ECE": 3}
    grade_rank = {"O": 5, "A+": 4, "A": 3, "B+": 2, "B": 1, "C": 0}

    # Pair each student with correlated attributes
    records = []
    # Create study bracket pool aligned with grade rank
    study_pool = []
    for s_cat, cnt in rem_study.items():
        study_pool.extend([s_cat] * cnt)

    # Sort grades high-to-low and study_pool high-to-low with tight correlation
    grade_idx = sorted(range(490), key=lambda i: grade_rank[grades[i]] + rng.normal(0, 0.35), reverse=True)
    study_sorted = sorted(study_pool, key=lambda s: {"High": 2, "Moderate": 1, "Low": 0}[s], reverse=True)
    assigned_study = [None] * 490
    for pos, idx in enumerate(grade_idx):
        assigned_study[idx] = study_sorted[pos]

    # Sort depts moderately toward higher grades so all 4 dept means can calibrate cleanly
    dept_idx = sorted(range(490), key=lambda i: grade_rank[grades[i]] + rng.normal(0, 3.6), reverse=True)
    dept_sorted = sorted(depts, key=lambda d: dept_order[d])
    assigned_dept = [None] * 490
    for pos, idx in enumerate(dept_idx):
        assigned_dept[idx] = dept_sorted[pos]

    for i in range(490):
        sid = 1011 + i
        dept = assigned_dept[i]
        grade = grades[i]
        s_cat = assigned_study[i]
        course = COURSES[i % 3]

        lo, hi = GRADE_RANGES[grade]
        hi = min(hi, COURSE_MAX[course])
        total = int(rng.integers(lo, hi + 1))

        # Split total into internal (max 40) and external (max 60)
        # Roughly 40% internal, 60% external with slight realistic variance
        ideal_internal = round(total * 0.40 + rng.normal(0, 1.2))
        internal = int(np.clip(ideal_internal, max(12, total - 60), min(40, total - 15)))
        external = total - internal

        # Study hours within assigned bracket
        if s_cat == "Low":
            hrs = round(float(rng.uniform(2.0, 5.8)), 1)
        elif s_cat == "Moderate":
            hrs = round(float(rng.uniform(6.0, 11.0)), 1)
        else:
            hrs = round(float(rng.uniform(11.2, 18.0)), 1)

        # Attendance correlated with total score and department
        base_att = 58.0 + (total - 45) * 0.78 + rng.normal(0, 2.2)
        if dept in ("AI&ML", "CSE"):
            base_att += 1.5
        else:
            base_att -= 0.5
        att = round(float(np.clip(base_att, 55.0, 100.0)), 1)
        # Snap to 0.5 increments for realistic attendance logs
        att = round(att * 2) / 2.0

        records.append([sid, dept, course, att, hrs, internal, external, total, grade])

    df_rest = pd.DataFrame(
        records,
        columns=[
            "student_id", "department", "course_id", "attendance_pct",
            "study_hours_wk", "internal_marks", "external_marks",
            "total_score", "final_grade",
        ],
    )
    df_sample = pd.DataFrame(SAMPLE_ROWS, columns=df_rest.columns)
    df = pd.concat([df_sample, df_rest], ignore_index=True)

    # Fine-tune attendance_pct per department (rows >= 10) to match exact target means
    for dept, target_mean in DEPT_MEAN_ATT.items():
        mask = (df["department"] == dept) & (df["student_id"] >= 1011)
        idxs = df.index[mask].tolist()
        for _ in range(3000):
            curr_mean = df.loc[df["department"] == dept, "attendance_pct"].mean()
            diff = target_mean - curr_mean
            if abs(diff) < 0.02:
                break
            step = 0.5 if diff > 0 else -0.5
            pick = int(rng.choice(idxs))
            new_val = df.at[pick, "attendance_pct"] + step
            if 55.0 <= new_val <= 100.0:
                df.at[pick, "attendance_pct"] = round(new_val, 1)

    # Fine-tune total_score within each student's grade range to match exact dept mean scores
    for dept, target_score in DEPT_MEAN_SCORE.items():
        mask = (df["department"] == dept) & (df["student_id"] >= 1011)
        idxs = df.index[mask].tolist()
        for _ in range(4000):
            curr_mean = df.loc[df["department"] == dept, "total_score"].mean()
            diff = target_score - curr_mean
            if abs(diff) < 0.02:
                break
            step = 1 if diff > 0 else -1
            pick = int(rng.choice(idxs))
            g = df.at[pick, "final_grade"]
            c = df.at[pick, "course_id"]
            lo, hi = GRADE_RANGES[g]
            hi = min(hi, COURSE_MAX[c])
            new_total = df.at[pick, "total_score"] + step
            if lo <= new_total <= hi:
                # Adjust external or internal while keeping bounds
                ext = df.at[pick, "external_marks"] + step
                if 15 <= ext <= 60:
                    df.at[pick, "external_marks"] = int(ext)
                    df.at[pick, "total_score"] = int(new_total)

    return df


def create_raw_with_issues(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Create a realistic raw CSV with minor missing values & whitespace to clean in EDA."""
    raw = clean_df.copy()
    # Inject 8 missing attendance values and 6 missing study_hours_wk values (only in rows 1011..1500)
    att_missing_idx = [42, 87, 134, 198, 256, 319, 388, 445]
    hrs_missing_idx = [63, 152, 211, 294, 367, 472]
    raw.loc[att_missing_idx, "attendance_pct"] = np.nan
    raw.loc[hrs_missing_idx, "study_hours_wk"] = np.nan
    # Add leading/trailing whitespace on a few department cells
    raw.loc[[55, 180, 310], "department"] = raw.loc[[55, 180, 310], "department"].apply(lambda x: f" {x} ")
    return raw


if __name__ == "__main__":
    clean_df = build_clean_dataset()
    raw_df = create_raw_with_issues(clean_df)

    clean_path = os.path.join(DATA_DIR, "student_performance_edadv.csv")
    raw_path = os.path.join(DATA_DIR, "student_performance_raw.csv")

    clean_df.to_csv(clean_path, index=False)
    raw_df.to_csv(raw_path, index=False)

    print(f"Saved clean dataset: {clean_path} ({clean_df.shape[0]} rows x {clean_df.shape[1]} cols)")
    print(f"Saved raw dataset:   {raw_path} (missing values: {int(raw_df.isnull().sum().sum())})")
    print("\nDepartment Summary:")
    print(clean_df.groupby("department").agg(
        count=("student_id", "count"),
        avg_att=("attendance_pct", "mean"),
        avg_score=("total_score", "mean"),
    ).round(1))
    print("\nGrade Counts:")
    print(clean_df["final_grade"].value_counts())
