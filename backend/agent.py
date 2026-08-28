import os
import json
from typing import Dict, Any, Optional
import pandas as pd
from backend.excel_reader import load_all_excel_files
from backend.validator import validate_inputs
from backend.scoring import calculate_compatibility_scores
from backend.optimizer import solve_faculty_allocation
from backend.excel_generator import generate_allocation_excel

try:
    from google import genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

class FacultyAllocationAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.client = None
        if HAS_GENAI and self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Gemini client initialization warning: {e}")

    def run_pipeline(
        self,
        pref_file_source: Any,
        exp_file_source: Any,
        num_sections: int,
        num_subjects: int,
        sections_per_faculty: int,
        max_subjects_per_faculty: int,
        course_file_source: Optional[Any] = None,
        dean_max_sections: int = 2,
        hod_max_sections: int = 3,
        high_exp_threshold: float = 8.0,
        weights: Optional[Dict[str, float]] = None,
        output_excel_path: str = "output/faculty_allocation.xlsx"
    ) -> Dict[str, Any]:
        """
        Full Agent Orchestration Workflow:
        1. Read Excel files & Course L-T-P-C Structure
        2. Validate Data & Designation Hours Constraints
        3. Score Compatibility (Strict 1st preference priority & least-preferred subject indexing)
        4. Optimize with OR-Tools CP-SAT (Designation bounds, High-Experience 2+1 split & 1 L + 2 T/P per section)
        5. Generate Output Excel
        6. Synthesize AI Explanation
        """
        agent_steps = []

        # Step 1: Read Files
        agent_steps.append({"step": 1, "action": "Read Excel Files, Course L-T-P-C & Extract Roles", "status": "In Progress"})
        pref_df, exp_df, course_df = load_all_excel_files(pref_file_source, exp_file_source, course_file_source)
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = f"Loaded {len(pref_df)} faculty preferences, {len(exp_df)} experience records, and {len(course_df)} course L-T-P-C details."

        # Step 2: Validate Data
        agent_steps.append({"step": 2, "action": "Validate Data & Designation Workload Limits", "status": "In Progress"})
        val_info = validate_inputs(
            pref_df=pref_df,
            exp_df=exp_df,
            num_sections=num_sections,
            num_subjects=num_subjects,
            sections_per_faculty=sections_per_faculty,
            max_subjects_per_faculty=max_subjects_per_faculty,
            course_df=course_df,
            dean_max_sections=dean_max_sections,
            hod_max_sections=hod_max_sections,
            high_exp_threshold=high_exp_threshold
        )
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = (
            f"Validation passed! Identified {val_info['deans_count']} Dean(s), {val_info['hods_count']} HOD(s), "
            f"and {val_info['high_exp_count']} High-Experience Faculty (course teaching exp >= {high_exp_threshold} yrs)."
        )

        # Step 3: Calculate Scores
        agent_steps.append({"step": 3, "action": "Calculate Compatibility & Least-Preferred Subject Index", "status": "In Progress"})
        scores_res = calculate_compatibility_scores(pref_df, exp_df, weights=weights)
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = (
            f"Computed compatibility scores for {len(scores_res['scores_df'])} faculty-subject pairs. "
            f"Prioritized 1st preference ranks and indexed least-preferred subjects for experienced faculty allocation."
        )

        # Step 4: Call Optimization Engine
        agent_steps.append({"step": 4, "action": "Solve Allocation with Google OR-Tools CP-SAT", "status": "In Progress"})
        allocation_res = solve_faculty_allocation(
            pref_df=pref_df,
            exp_df=exp_df,
            scores_dict=scores_res,
            num_sections=num_sections,
            num_subjects=num_subjects,
            sections_per_faculty=sections_per_faculty,
            max_subjects_per_faculty=max_subjects_per_faculty,
            course_df=course_df,
            dean_max_sections=dean_max_sections,
            hod_max_sections=hod_max_sections,
            high_exp_threshold=high_exp_threshold
        )
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = (
            f"OR-Tools solver status: {allocation_res['status']}. "
            f"Average score: {allocation_res['average_score']}/100. Applied 2+1 section split rule to {allocation_res.get('high_exp_faculty_count', 0)} high-experience faculty."
        )

        # Step 5: Generate Excel
        agent_steps.append({"step": 5, "action": "Generate Workload Excel Workbook", "status": "In Progress"})
        excel_path = generate_allocation_excel(allocation_res, output_excel_path)
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = f"Excel report matching target workload table saved to {excel_path}."

        # Step 6: AI Explanation
        agent_steps.append({"step": 6, "action": "Generate Allocation Executive Summary", "status": "In Progress"})
        ai_explanation = self._generate_explanation(allocation_res, scores_res["scores_df"])
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = "Executive summary synthesized successfully."

        return {
            "success": True,
            "agent_steps": agent_steps,
            "summary": {
                "num_sections": allocation_res["num_sections"],
                "num_subjects": allocation_res["num_subjects"],
                "sections_per_faculty": allocation_res["sections_per_faculty"],
                "faculty_required_per_subject": allocation_res["faculty_required_per_subject"],
                "high_exp_threshold": allocation_res.get("high_exp_threshold", high_exp_threshold),
                "high_exp_faculty_count": allocation_res.get("high_exp_faculty_count", 0),
                "total_assignments": allocation_res["total_assignments"],
                "average_score": allocation_res["average_score"],
                "status": allocation_res["status"],
                "excel_file": excel_path
            },
            "allocation_data": allocation_res,
            "ai_explanation": ai_explanation
        }

    def _generate_explanation(self, allocation_res: Dict[str, Any], scores_df: pd.DataFrame) -> str:
        """Generates natural language executive summary explaining L-T-P-C, high-experience 2+1 split, and designation hour bounds."""
        fac_allocs = allocation_res["faculty_allocations"]
        avg_score = allocation_res["average_score"]
        subjects = allocation_res["subjects"]
        c_details = allocation_res.get("course_details", {})
        high_exp_count = allocation_res.get("high_exp_faculty_count", 0)

        summary_text = (
            f"### Executive Allocation Summary\n"
            f"- **Optimization Status**: {allocation_res['status']}\n"
            f"- **Average Compatibility Score**: **{avg_score} / 100**\n"
            f"- **Sections**: {allocation_res['num_sections']} | **Subjects**: {allocation_res['num_subjects']}\n"
            f"- **High-Experience Rule Applied**: **{high_exp_count} faculty** with course teaching exp >= {allocation_res.get('high_exp_threshold', 8.0)} yrs received **2 sections in their highest-experienced course + 1 section in their 2nd highest-experienced course**.\n"
            f"- **Designation Workload Hours Applied**:\n"
            f"  - **Deans**: 4–6 hrs/wk\n"
            f"  - **HODs**: 10–12 hrs/wk\n"
            f"  - **Associate Professors**: 14–16 hrs/wk\n"
            f"  - **Assistant Professors**: 16–18 hrs/wk\n"
            f"- **Component Ratio**: Each section has 1 Main Lecture (L) faculty and 2 Tutorial/Practical (T/P) faculty.\n\n"
            f"### Subject L-T-P-C & Assignment Breakdown\n"
        )

        highlights = []
        for subj in subjects:
            ltpc = c_details.get(subj, {}).get("L-T-P-C", "N/A")
            tot_h = c_details.get(subj, {}).get("Total_Hours", 5)
            subj_allocs = [a for a in fac_allocs if a["Subject"] == subj]
            assigned_str = ", ".join([
                f"**{a['Lecture_Faculty_Name']}** ({a['Lecture_Designation']} - {a['Sections']} [{a['Num_Sections']} Secs, {a['Experience_Years']} yrs exp] - {a['Assigned_Weekly_Hours']} hrs/wk)"
                for a in subj_allocs
            ])
            highlights.append(f"- **{subj}** `[{ltpc}]` ({tot_h} hrs/sec): Assigned -> {assigned_str}")

        details_body = "\n".join(highlights)
        fallback_explanation = summary_text + details_body

        if self.client:
            try:
                prompt = (
                    "You are an AI Faculty Allocation Agent. Analyze the following optimal allocation result "
                    "produced by Google OR-Tools and write a professional executive summary explaining how L-T-P-C course structures "
                    "and designation workload hours (Deans: 4-6 hrs, HODs: 10-12 hrs, Associate Profs: 14-16 hrs, Assistant Profs: 16-18 hrs) "
                    "were satisfied.\n\n"
                    f"Data JSON:\n{json.dumps(fac_allocs, indent=2)}\n\n"
                    "Provide a clear, formatted markdown summary."
                )
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                print(f"Gemini generation call failed, using fallback: {e}")

        return fallback_explanation

