import os
import json
from typing import Dict, Any, Optional
import pandas as pd
from backend.excel_reader import load_both_excel_files
from backend.validator import validate_inputs
from backend.scoring import calculate_compatibility_scores
from backend.optimizer import solve_faculty_allocation
from backend.excel_generator import generate_allocation_excel

# Optional Gemini client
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
        weights: Optional[Dict[str, float]] = None,
        output_excel_path: str = "output/faculty_allocation.xlsx"
    ) -> Dict[str, Any]:
        """
        Full Agent Orchestration Workflow:
        1. Read Excel files
        2. Validate Data
        3. Score Compatibility
        4. Optimize with OR-Tools
        5. Generate Output Excel
        6. Synthesize AI Explanation
        """
        agent_steps = []

        # Step 1: Read Files
        agent_steps.append({"step": 1, "action": "Read Excel Files", "status": "In Progress"})
        pref_df, exp_df = load_both_excel_files(pref_file_source, exp_file_source)
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = f"Loaded {len(pref_df)} preference rows and {len(exp_df)} experience rows."

        # Step 2: Validate Data
        agent_steps.append({"step": 2, "action": "Validate Data & Constraints", "status": "In Progress"})
        val_info = validate_inputs(
            pref_df=pref_df,
            exp_df=exp_df,
            num_sections=num_sections,
            num_subjects=num_subjects,
            sections_per_faculty=sections_per_faculty,
            max_subjects_per_faculty=max_subjects_per_faculty
        )
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = (
            f"Validation passed! Required faculty per subject: {val_info['faculty_required_per_subject']}. "
            f"Divisibility check: {num_sections} % {sections_per_faculty} == 0."
        )

        # Step 3: Calculate Scores
        agent_steps.append({"step": 3, "action": "Calculate Compatibility Scores", "status": "In Progress"})
        scores_res = calculate_compatibility_scores(pref_df, exp_df, weights=weights)
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = (
            f"Computed scores for {len(scores_res['scores_df'])} faculty-subject pairs using weights: "
            f"Pref {int(scores_res['weights_used']['preference']*100)}%, Exp {int(scores_res['weights_used']['experience']*100)}%, "
            f"Skill {int(scores_res['weights_used']['skill']*100)}%, Qual {int(scores_res['weights_used']['qualification']*100)}%."
        )

        # Step 4: Call Optimization Engine
        agent_steps.append({"step": 4, "action": "Solve Allocation with Google OR-Tools", "status": "In Progress"})
        allocation_res = solve_faculty_allocation(
            pref_df=pref_df,
            exp_df=exp_df,
            scores_dict=scores_res,
            num_sections=num_sections,
            num_subjects=num_subjects,
            sections_per_faculty=sections_per_faculty,
            max_subjects_per_faculty=max_subjects_per_faculty
        )
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = (
            f"OR-Tools solver status: {allocation_res['status']}. "
            f"Average score: {allocation_res['average_score']}/100."
        )

        # Step 5: Generate Excel
        agent_steps.append({"step": 5, "action": "Generate Final Excel Workbook", "status": "In Progress"})
        excel_path = generate_allocation_excel(allocation_res, output_excel_path)
        agent_steps[-1]["status"] = "Completed"
        agent_steps[-1]["details"] = f"Excel report successfully generated at {excel_path}."

        # Step 6: AI Explanation
        agent_steps.append({"step": 6, "action": "Generate Allocation Explanation", "status": "In Progress"})
        ai_explanation = self._generate_explanation(allocation_res, scores_res["scores_df"])
        agent_steps[-1]["status"] = "Completed"

        return {
            "success": True,
            "agent_steps": agent_steps,
            "summary": {
                "num_sections": allocation_res["num_sections"],
                "num_subjects": allocation_res["num_subjects"],
                "sections_per_faculty": allocation_res["sections_per_faculty"],
                "faculty_required_per_subject": allocation_res["faculty_required_per_subject"],
                "total_assignments": allocation_res["total_assignments"],
                "average_score": allocation_res["average_score"],
                "status": allocation_res["status"],
                "excel_file": excel_path
            },
            "allocation_data": allocation_res,
            "ai_explanation": ai_explanation
        }

    def _generate_explanation(self, allocation_res: Dict[str, Any], scores_df: pd.DataFrame) -> str:
        """Generates natural language breakdown using Gemini LLM if available, or deterministic template engine."""
        fac_allocs = allocation_res["faculty_allocations"]
        avg_score = allocation_res["average_score"]
        subjects = allocation_res["subjects"]

        # Structured summary text
        summary_text = (
            f"### Allocation Summary\n"
            f"- **Overall Status**: {allocation_res['status']}\n"
            f"- **Average Compatibility Score**: **{avg_score} / 100**\n"
            f"- **Sections**: {allocation_res['num_sections']} | **Subjects**: {allocation_res['num_subjects']} | **Sections/Faculty**: {allocation_res['sections_per_faculty']}\n"
            f"- **Faculty Required per Subject**: {allocation_res['faculty_required_per_subject']}\n\n"
            f"### Key Assignment Highlights\n"
        )

        highlights = []
        for subj in subjects:
            subj_allocs = [a for a in fac_allocs if a["Subject"] == subj]
            assigned_str = ", ".join([f"**{a['Faculty_Name']}** ({a['Faculty_ID']} - Score: {a['Score']})" for a in subj_allocs])
            highlights.append(f"- **{subj}**: Assigned to {len(subj_allocs)} faculty members -> {assigned_str}")

        details_body = "\n".join(highlights)
        fallback_explanation = summary_text + details_body

        if self.client:
            try:
                prompt = (
                    "You are an AI Faculty Allocation Agent. Analyze the following optimal allocation result "
                    "produced by Google OR-Tools and write a professional executive summary explaining why these faculty "
                    "members were assigned to their respective subjects based on high preference ranks, experience, and skill levels.\n\n"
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
                print(f"Gemini generation call failed, using fallback explanation: {e}")

        return fallback_explanation
