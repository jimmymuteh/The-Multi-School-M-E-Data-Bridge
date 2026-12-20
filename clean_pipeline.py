from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw_schools")
OUT_DIR = Path("data/output")

# Map common header variants to one canonical schema
COLUMN_ALIASES: dict[str, str] = {
    "student_id": "student_id",
    "learner_id": "student_id",
    "upi": "student_id",
    "adm_no": "student_id",
    "student_name": "student_name",
    "learner_name": "student_name",
    "full_name": "student_name",
    "school": "school_name",
    "school_name": "school_name",
    "institution": "school_name",
    "grade": "grade",
    "class": "grade",
    "level": "grade",
    "attendance_pct": "attendance_pct",
    "attendance": "attendance_pct",
    "attendance_%": "attendance_pct",
    "score": "score",
    "assessment_score": "score",
    "avg_score": "score",
    "term_date": "term_date",
    "reporting_date": "term_date",
    "date": "term_date",
}

CANONICAL_COLUMNS = [
    "source_file",
    "source_row",
    "student_id",
    "student_name",
    "school_name",
    "grade",
    "attendance_pct",
    "score",
    "term_date",
]

VALID_GRADES = {"Grade 7", "Grade 8", "Grade 9"}
GRADE_NORMALIZATION = {
    "grade7": "Grade 7",
    "g7": "Grade 7",
    "7": "Grade 7",
    "grade8": "Grade 8",
    "g8": "Grade 8",
    "8": "Grade 8",
    "grade9": "Grade 9",
    "g9": "Grade 9",
    "9": "Grade 9",
}


def normalize_header(col: object) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "_", str(col).strip().lower()).strip("_")
    return COLUMN_ALIASES.get(cleaned, cleaned)


def normalize_grade(val: object) -> str:
    if pd.isna(val):
        return ""
    key = re.sub(r"[^a-z0-9]+", "", str(val).strip().lower())
    return GRADE_NORMALIZATION.get(key, str(val).strip().title())


def dataframe_to_excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for sheet_name, df in sheets.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
    buffer.seek(0)
    return buffer.getvalue()


def read_school_file(file_path: Path) -> pd.DataFrame:
    if file_path.suffix.lower() == ".csv":
        df = pd.read_csv(file_path, dtype=str)
    else:
        df = pd.read_excel(file_path, dtype=str)

    df = df.rename(columns={c: normalize_header(c) for c in df.columns})
    for col in [
        "student_id",
        "student_name",
        "school_name",
        "grade",
        "attendance_pct",
        "score",
        "term_date",
    ]:
        if col not in df.columns:
            df[col] = pd.NA

    df["source_file"] = file_path.name
    df["source_row"] = df.index + 2
    return df[CANONICAL_COLUMNS]


def read_uploaded_file(name: str, content: bytes) -> pd.DataFrame:
    suffix = Path(name).suffix.lower()
    buffer = BytesIO(content)
    if suffix == ".csv":
        df = pd.read_csv(buffer, dtype=str)
    else:
        df = pd.read_excel(buffer, dtype=str)

    df = df.rename(columns={c: normalize_header(c) for c in df.columns})
    for col in [
        "student_id",
        "student_name",
        "school_name",
        "grade",
        "attendance_pct",
        "score",
        "term_date",
    ]:
        if col not in df.columns:
            df[col] = pd.NA

    df["source_file"] = name
    df["source_row"] = df.index + 2
    return df[CANONICAL_COLUMNS]


def _clean_frames(frames: list[pd.DataFrame]) -> dict[str, object]:
    raw_all = pd.concat(frames, ignore_index=True)

    errors: list[dict[str, object]] = []
    clean_mask = pd.Series(True, index=raw_all.index)

    student_ids = raw_all["student_id"].fillna("").astype(str).str.strip().str.upper()
    names = raw_all["student_name"].fillna("").astype(str).str.strip().str.title()
    schools = raw_all["school_name"].fillna("").astype(str).str.strip().str.title()
    grades = raw_all["grade"].apply(normalize_grade)

    attendance = pd.to_numeric(
        raw_all["attendance_pct"].astype(str).str.replace("%", "", regex=False).str.strip(),
        errors="coerce",
    )
    scores = pd.to_numeric(raw_all["score"], errors="coerce")
    dates = pd.to_datetime(raw_all["term_date"], errors="coerce")

    dup_ids = student_ids[student_ids != ""].duplicated(keep="first")
    duplicate_row_indices = set(dup_ids[dup_ids].index)

    for idx, row in raw_all.iterrows():
        reasons: list[str] = []
        sid = student_ids.loc[idx]
        name = names.loc[idx]
        school = schools.loc[idx]
        grade = grades.loc[idx]
        att = attendance.loc[idx]
        score = scores.loc[idx]
        dt = dates.loc[idx]

        if not sid:
            reasons.append("Missing student_id")
        elif idx in duplicate_row_indices:
            reasons.append(f"Duplicate student_id ({sid})")
        if not name:
            reasons.append("Missing student_name")
        if not school:
            reasons.append("Missing school_name")
        if grade not in VALID_GRADES:
            reasons.append(f"Invalid grade ('{row['grade']}')")
        if pd.isna(att) or not (0 <= att <= 100):
            reasons.append(f"Out-of-range/invalid attendance ('{row['attendance_pct']}')")
        if pd.isna(score) or not (0 <= score <= 100):
            reasons.append(f"Out-of-range/invalid score ('{row['score']}')")
        if pd.isna(dt):
            reasons.append(f"Invalid term_date ('{row['term_date']}')")

        if reasons:
            clean_mask.loc[idx] = False
            errors.append(
                {
                    "source_file": row["source_file"],
                    "source_row": row["source_row"],
                    "student_id": sid or row["student_id"],
                    "student_name": name or row["student_name"],
                    "school_name": school or row["school_name"],
                    "grade": grade or row["grade"],
                    "error_reasons": "; ".join(reasons),
                }
            )

    master_df = raw_all.loc[clean_mask].copy()
    master_df["student_id"] = student_ids.loc[clean_mask]
    master_df["student_name"] = names.loc[clean_mask]
    master_df["school_name"] = schools.loc[clean_mask]
    master_df["grade"] = grades.loc[clean_mask]
    master_df["attendance_pct"] = attendance.loc[clean_mask].round(1)
    master_df["score"] = scores.loc[clean_mask].round(1)
    master_df["term_date"] = dates.loc[clean_mask].dt.strftime("%Y-%m-%d")

    summary_df = (
        master_df.groupby(["school_name", "grade"], dropna=False)
        .agg(
            verified_students=("student_id", "count"),
            avg_attendance_pct=("attendance_pct", "mean"),
            avg_score=("score", "mean"),
        )
        .reset_index()
        .round({"avg_attendance_pct": 1, "avg_score": 1})
    )

    error_df = pd.DataFrame(
        errors,
        columns=[
            "source_file",
            "source_row",
            "student_id",
            "student_name",
            "school_name",
            "grade",
            "error_reasons",
        ],
    )

    return {
        "total_rows": len(raw_all),
        "master_df": master_df,
        "summary_df": summary_df,
        "error_df": error_df,
        "master_xlsx": dataframe_to_excel_bytes(
            {"master_records": master_df, "school_summary": summary_df}
        ),
        "error_xlsx": dataframe_to_excel_bytes({"quarantined_rows": error_df}),
    }


def process_uploads(files: list[tuple[str, bytes]]) -> dict[str, object]:
    frames = [read_uploaded_file(name, data) for name, data in files]
    return _clean_frames(frames)


def run_pipeline() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(
        [p for p in RAW_DIR.iterdir() if p.suffix.lower() in {".xlsx", ".xls", ".csv"}]
    )

    if not files:
        print(f"No school files found in {RAW_DIR.resolve()}")
        return

    frames = [read_school_file(f) for f in files]
    result = _clean_frames(frames)

    master_path = OUT_DIR / "master_clean_data.xlsx"
    error_path = OUT_DIR / "error_log.xlsx"

    master_path.write_bytes(result["master_xlsx"])
    error_path.write_bytes(result["error_xlsx"])

    print(f"Processed {len(files)} files | Total rows: {result['total_rows']}")
    print(f"Clean rows: {len(result['master_df'])} -> {master_path}")
    print(f"Quarantined rows: {len(result['error_df'])} -> {error_path}")


if __name__ == "__main__":
    run_pipeline()