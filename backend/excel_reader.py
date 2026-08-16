import pandas as pd
from typing import Union, BinaryIO, Tuple

def derive_skill_level(exp_years: float) -> str:
    if exp_years >= 8:
        return "Expert"
    elif exp_years >= 5:
        return "Advanced"
    elif exp_years >= 2:
        return "Intermediate"
    else:
        return "Beginner"

def parse_wide_combined_sheet(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Parses a single wide-format Excel sheet (like the image uploaded by user)
    into standard Preferences and Experience DataFrames.
    """
    df.columns = [str(col).strip() for col in df.columns]
    
    # Identify faculty name column
    name_col = None
    for c in ["Faculty Name", "Faculty_Name", "FacultyName", "Name"]:
        if c in df.columns:
            name_col = c
            break
    if not name_col:
        name_col = df.columns[0]

    qual_col = None
    for c in ["Qualification", "Degree"]:
        if c in df.columns:
            qual_col = c
            break

    pref_rows = []
    exp_rows = []

    for idx, row in df.iterrows():
        fac_id = f"F{idx+1:03d}"
        fac_name = str(row[name_col]).strip() if pd.notna(row[name_col]) else f"Faculty_{idx+1}"
        qual = str(row[qual_col]).strip() if qual_col and pd.notna(row[qual_col]) else "M.Tech"

        p_dict = {
            "Faculty_ID": fac_id,
            "Faculty_Name": fac_name
        }

        # Check preferences 1 to 5
        for rank in range(1, 6):
            # Look for matching preference and experience column names
            pref_val = None
            exp_val = 0.0

            for col in df.columns:
                col_lower = col.lower()
                if f"preference {rank}" in col_lower or f"preference_{rank}" in col_lower or f"course preference {rank}" in col_lower:
                    pref_val = str(row[col]).strip() if pd.notna(row[col]) else None
                elif f"experience in course {rank}" in col_lower or f"exp_{rank}" in col_lower or f"experience_{rank}" in col_lower or f"experience {rank}" in col_lower:
                    exp_val = pd.to_numeric(row[col], errors='coerce')
                    exp_val = float(exp_val) if pd.notna(exp_val) else 0.0

            p_dict[f"Preference_{rank}"] = pref_val

            if pref_val:
                exp_rows.append({
                    "Faculty_ID": fac_id,
                    "Subject": pref_val,
                    "Qualification": qual,
                    "Skill_Level": derive_skill_level(exp_val),
                    "Experience_Years": exp_val
                })

        pref_rows.append(p_dict)

    pref_df = pd.DataFrame(pref_rows)
    exp_df = pd.DataFrame(exp_rows)

    return pref_df, exp_df

def read_faculty_preferences(file_source: Union[str, BinaryIO]) -> pd.DataFrame:
    """Reads faculty preferences Excel file into a cleaned DataFrame."""
    df = pd.read_excel(file_source)
    df.columns = [str(col).strip() for col in df.columns]

    # Check if wide format
    if any("course preference" in c.lower() for c in df.columns):
        pref_df, _ = parse_wide_combined_sheet(df)
        return pref_df

    expected_cols = ["Faculty_ID", "Faculty_Name", "Preference_1", "Preference_2", "Preference_3", "Preference_4", "Preference_5"]
    for col in expected_cols:
        if col not in df.columns:
            matched = False
            for actual_col in df.columns:
                if actual_col.lower() == col.lower():
                    df.rename(columns={actual_col: col}, inplace=True)
                    matched = True
                    break

    for col in df.columns:
        if df[col].dtype == object or df[col].dtype == 'string':
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace({'nan': None, 'None': None, '': None})

    df.dropna(subset=["Faculty_ID"], inplace=True)
    return df

def read_faculty_experience(file_source: Union[str, BinaryIO]) -> pd.DataFrame:
    """Reads faculty experience & qualification Excel file into a cleaned DataFrame."""
    df = pd.read_excel(file_source)
    df.columns = [str(col).strip() for col in df.columns]

    # Check if wide format
    if any("course preference" in c.lower() for c in df.columns):
        _, exp_df = parse_wide_combined_sheet(df)
        return exp_df

    expected_cols = ["Faculty_ID", "Subject", "Qualification", "Skill_Level", "Experience_Years"]
    for col in expected_cols:
        if col not in df.columns:
            matched = False
            for actual_col in df.columns:
                if actual_col.lower() == col.lower():
                    df.rename(columns={actual_col: col}, inplace=True)
                    matched = True
                    break

    for col in ["Faculty_ID", "Subject", "Qualification", "Skill_Level"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace({'nan': None, 'None': None, '': None})

    if "Experience_Years" in df.columns:
        df["Experience_Years"] = pd.to_numeric(df["Experience_Years"], errors='coerce').fillna(0)

    df.dropna(subset=["Faculty_ID", "Subject"], inplace=True)
    return df

def load_both_excel_files(pref_file: Union[str, BinaryIO], exp_file: Union[str, BinaryIO]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Loads and returns cleaned preferences and experience DataFrames."""
    # Check if pref_file itself is a combined sheet
    if isinstance(pref_file, str):
        df_check = pd.read_excel(pref_file)
        if any("course preference" in c.lower() for c in df_check.columns):
            return parse_wide_combined_sheet(df_check)

    pref_df = read_faculty_preferences(pref_file)
    exp_df = read_faculty_experience(exp_file)
    return pref_df, exp_df
