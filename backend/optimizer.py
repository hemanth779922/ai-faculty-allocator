import math
from typing import Dict, Any, List, Tuple
import pandas as pd
from ortools.sat.python import cp_model

def get_section_label(index: int) -> str:
    """Generates standard letter section names: A, B, C... Z, AA, AB..."""
    label = ""
    while index >= 0:
        label = chr(65 + (index % 26)) + label
        index = (index // 26) - 1
    return label

def solve_faculty_allocation(
    pref_df: pd.DataFrame,
    exp_df: pd.DataFrame,
    scores_dict: Dict[str, Any],
    num_sections: int,
    num_subjects: int,
    sections_per_faculty: int,
    max_subjects_per_faculty: int
) -> Dict[str, Any]:
    """
    Formulates and solves the Faculty-Subject-Section Allocation problem using Google OR-Tools CP-SAT.
    """
    scores_df = scores_dict["scores_df"]
    score_matrix = scores_dict["score_matrix"] # (fac_id, subject) -> float score

    # Extract unique faculty list and names
    fac_names = {}
    for _, row in pref_df.iterrows():
        f_id = str(row["Faculty_ID"]).strip()
        fac_names[f_id] = str(row.get("Faculty_Name", f_id)).strip()

    faculty_list = sorted(list(fac_names.keys()))

    # Extract active subjects ordered by qualified faculty count descending
    subject_counts = {}
    for _, row in exp_df.iterrows():
        s = str(row["Subject"]).strip()
        f = str(row["Faculty_ID"]).strip()
        if score_matrix.get((f, s), 0) > 0:
            subject_counts[s] = subject_counts.get(s, 0) + 1

    all_subjects_in_exp = sorted(list(exp_df["Subject"].dropna().unique()), key=lambda s: subject_counts.get(s, 0), reverse=True)
    subjects_list = all_subjects_in_exp[:num_subjects]

    if len(subjects_list) < num_subjects:
        raise ValueError(
            f"Requested {num_subjects} subjects, but only {len(subjects_list)} subjects were found in experience data: {subjects_list}"
        )

    faculty_required_per_subject = num_sections // sections_per_faculty
    num_blocks = faculty_required_per_subject

    # Create CP-SAT model
    model = cp_model.CpModel()

    # Decision Variables: x[f, s, b] in {0, 1}
    x = {}
    y = {} # y[f, s] = 1 if faculty f teaches subject s

    for f in faculty_list:
        for s in subjects_list:
            y[(f, s)] = model.NewBoolVar(f"y_{f}_{s}")
            for b in range(num_blocks):
                x[(f, s, b)] = model.NewBoolVar(f"x_{f}_{s}_{b}")

            # Link x and y: x[f, s, b] <= y[f, s]
            for b in range(num_blocks):
                model.Add(x[(f, s, b)] <= y[(f, s)])

            # Faculty can teach at most 1 block of subject s
            model.Add(sum(x[(f, s, b)] for b in range(num_blocks)) == y[(f, s)])

    # Constraint 1: Every block b for subject s must have exactly 1 assigned faculty
    for s in subjects_list:
        for b in range(num_blocks):
            model.Add(sum(x[(f, s, b)] for f in faculty_list) == 1)

    # Constraint 2: Subject load limit per faculty
    for f in faculty_list:
        model.Add(sum(y[(f, s)] for s in subjects_list) <= max_subjects_per_faculty)

    # Constraint 3: Forbid assignment if faculty has no qualified entry/score for subject
    for f in faculty_list:
        for s in subjects_list:
            score = score_matrix.get((f, s), 0.0)
            if score <= 0:
                model.Add(y[(f, s)] == 0)

    # Objective: Maximize total compatibility score
    objective_terms = []
    for f in faculty_list:
        for s in subjects_list:
            score = score_matrix.get((f, s), 0.0)
            if score > 0:
                score_int = int(round(score * 100)) # Scale for integer solver
                for b in range(num_blocks):
                    objective_terms.append(score_int * x[(f, s, b)])

    model.Maximize(sum(objective_terms))

    # Solve
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 30.0
    status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        # Diagnose infeasibility
        subject_capacities = {}
        for s in subjects_list:
            qual_count = sum(1 for f in faculty_list if score_matrix.get((f, s), 0) > 0)
            subject_capacities[s] = qual_count

        details = []
        for s, cnt in subject_capacities.items():
            if cnt < faculty_required_per_subject:
                details.append(f"Subject '{s}' needs {faculty_required_per_subject} faculty, but only {cnt} qualified faculty exist.")

        raise ValueError(
            "Optimization problem is INFEASIBLE. Constraints cannot be satisfied simultaneously. " + 
            (" ".join(details) if details else "Check if total faculty count or max subjects per faculty limit is too restrictive.")
        )

    # Reconstruct allocation details
    section_names = [get_section_label(i) for i in range(num_sections)]
    section_blocks = []
    for b in range(num_blocks):
        start_idx = b * sections_per_faculty
        end_idx = start_idx + sections_per_faculty
        blk_sections = section_names[start_idx:end_idx]
        section_blocks.append(blk_sections)

    # Allocations mapping
    # 1. Section -> Subject -> Faculty_ID / Name
    final_allocation_matrix = {sec: {} for sec in section_names}
    faculty_allocations = []
    total_score = 0.0
    assignment_count = 0

    for s in subjects_list:
        for b in range(num_blocks):
            assigned_f = None
            for f in faculty_list:
                if solver.Value(x[(f, s, b)]) == 1:
                    assigned_f = f
                    break
            
            if assigned_f:
                f_name = fac_names.get(assigned_f, assigned_f)
                blk_secs = section_blocks[b]
                sec_str = ", ".join(blk_secs)

                score_info = scores_df[(scores_df["Faculty_ID"] == assigned_f) & (scores_df["Subject"] == s)]
                if not score_info.empty:
                    s_row = score_info.iloc[0]
                    pref_rank = s_row["Preference_Rank"]
                    exp_years = s_row["Experience_Years"]
                    skill_lvl = s_row["Skill_Level"]
                    score_val = s_row["Final_Score"]
                else:
                    pref_rank = "N/A"
                    exp_years = 0
                    skill_lvl = "N/A"
                    score_val = score_matrix.get((assigned_f, s), 0.0)

                total_score += score_val
                assignment_count += 1

                for sec in blk_secs:
                    final_allocation_matrix[sec][s] = f"{assigned_f} ({f_name})"

                faculty_allocations.append({
                    "Faculty_ID": str(assigned_f),
                    "Faculty_Name": str(f_name),
                    "Subject": str(s),
                    "Sections": str(sec_str),
                    "Preference_Rank": int(pref_rank) if isinstance(pref_rank, (int, float)) and not math.isnan(pref_rank) else (pref_rank if isinstance(pref_rank, str) else "N/A"),
                    "Experience_Years": float(exp_years),
                    "Skill_Level": str(skill_lvl),
                    "Score": float(score_val)
                })

    avg_score = float(round(total_score / assignment_count, 2)) if assignment_count > 0 else 0.0

    return {
        "status": "OPTIMAL" if status == cp_model.OPTIMAL else "FEASIBLE",
        "num_sections": int(num_sections),
        "num_subjects": int(num_subjects),
        "sections_per_faculty": int(sections_per_faculty),
        "faculty_required_per_subject": int(faculty_required_per_subject),
        "total_assignments": int(assignment_count),
        "average_score": float(avg_score),
        "subjects": [str(s) for s in subjects_list],
        "section_names": [str(sec) for sec in section_names],
        "final_allocation_matrix": final_allocation_matrix,
        "faculty_allocations": faculty_allocations
    }
