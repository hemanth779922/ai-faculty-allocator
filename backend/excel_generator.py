import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from typing import Dict, Any

def generate_allocation_excel(allocation_result: Dict[str, Any], output_path: str) -> str:
    """
    Generates a beautifully styled Excel workbook with 3 sheets:
    Sheet 1: Final Allocation (Pivot of Section vs Subject)
    Sheet 2: Faculty Allocation (Detailed Faculty assignments)
    Sheet 3: Summary (Metrics & Stats)
    """
    wb = openpyxl.Workbook()
    # Remove default active sheet
    wb.remove(wb.active)

    # Styles
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid") # Dark slate
    header_font = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    
    accent_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid") # Indigo accent
    accent_font = Font(name="Arial", size=11, bold=True, color="FFFFFF")

    alt_row_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

    bold_font = Font(name="Arial", size=10, bold=True, color="1E293B")
    regular_font = Font(name="Arial", size=10, color="334155")
    
    thin_border_side = Side(border_style="thin", color="CBD5E1")
    thin_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)

    # ----------------------------------------------------
    # SHEET 1: Final Allocation
    # ----------------------------------------------------
    ws1 = wb.create_sheet(title="Final Allocation")
    ws1.views.sheetView[0].showGridLines = True

    subjects = allocation_result["subjects"]
    section_names = allocation_result["section_names"]
    matrix = allocation_result["final_allocation_matrix"]

    headers_ws1 = ["Section"] + subjects
    ws1.append(headers_ws1)

    # Style Header Row
    for col_num in range(1, len(headers_ws1) + 1):
        cell = ws1.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    ws1.row_dimensions[1].height = 28

    # Populate Data
    row_idx = 2
    for sec in section_names:
        row_data = [sec]
        for subj in subjects:
            fac_val = matrix.get(sec, {}).get(subj, "N/A")
            row_data.append(fac_val)
        ws1.append(row_data)

        fill_color = alt_row_fill if row_idx % 2 == 0 else white_fill
        ws1.row_dimensions[row_idx].height = 22
        
        # Style cells
        ws1.cell(row=row_idx, column=1).font = bold_font
        ws1.cell(row=row_idx, column=1).alignment = Alignment(horizontal="center", vertical="center")
        ws1.cell(row=row_idx, column=1).fill = fill_color
        ws1.cell(row=row_idx, column=1).border = thin_border

        for c_idx in range(2, len(headers_ws1) + 1):
            cell = ws1.cell(row=row_idx, column=c_idx)
            cell.font = regular_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.fill = fill_color
            cell.border = thin_border
        row_idx += 1

    # ----------------------------------------------------
    # SHEET 2: Faculty Allocation
    # ----------------------------------------------------
    ws2 = wb.create_sheet(title="Faculty Allocation")
    ws2.views.sheetView[0].showGridLines = True

    headers_ws2 = ["Faculty_ID", "Faculty_Name", "Subject", "Sections", "Preference Rank", "Experience", "Skill", "Score"]
    ws2.append(headers_ws2)

    for col_num in range(1, len(headers_ws2) + 1):
        cell = ws2.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    ws2.row_dimensions[1].height = 28

    fac_allocs = allocation_result["faculty_allocations"]
    r_idx = 2
    for item in fac_allocs:
        row_vals = [
            item["Faculty_ID"],
            item["Faculty_Name"],
            item["Subject"],
            item["Sections"],
            item["Preference_Rank"],
            f"{item['Experience_Years']} yrs",
            item["Skill_Level"],
            item["Score"]
        ]
        ws2.append(row_vals)
        fill_color = alt_row_fill if r_idx % 2 == 0 else white_fill
        ws2.row_dimensions[r_idx].height = 22

        for c_num in range(1, len(headers_ws2) + 1):
            cell = ws2.cell(row=r_idx, column=c_num)
            cell.font = regular_font
            cell.fill = fill_color
            cell.border = thin_border
            if c_num in [1, 4, 5]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c_num in [6, 8]:
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
        r_idx += 1

    # ----------------------------------------------------
    # SHEET 3: Summary
    # ----------------------------------------------------
    ws3 = wb.create_sheet(title="Summary")
    ws3.views.sheetView[0].showGridLines = True

    ws3.append(["Metric", "Value"])
    ws3.cell(row=1, column=1).fill = accent_fill
    ws3.cell(row=1, column=1).font = accent_font
    ws3.cell(row=1, column=2).fill = accent_fill
    ws3.cell(row=1, column=2).font = accent_font
    ws3.row_dimensions[1].height = 28

    summary_rows = [
        ("Number of Sections", allocation_result["num_sections"]),
        ("Number of Subjects", allocation_result["num_subjects"]),
        ("Sections per Faculty", allocation_result["sections_per_faculty"]),
        ("Faculty Required per Subject", allocation_result["faculty_required_per_subject"]),
        ("Total Assignments", allocation_result["total_assignments"]),
        ("Average Compatibility Score", allocation_result["average_score"]),
        ("Allocation Status", allocation_result["status"])
    ]

    s_idx = 2
    for metric, val in summary_rows:
        ws3.append([metric, val])
        fill_color = alt_row_fill if s_idx % 2 == 0 else white_fill
        ws3.row_dimensions[s_idx].height = 24
        
        c1 = ws3.cell(row=s_idx, column=1)
        c1.font = bold_font
        c1.fill = fill_color
        c1.border = thin_border

        c2 = ws3.cell(row=s_idx, column=2)
        c2.font = regular_font
        c2.fill = fill_color
        c2.border = thin_border
        c2.alignment = Alignment(horizontal="center", vertical="center")
        s_idx += 1

    # Auto-adjust column widths for all sheets
    for ws in [ws1, ws2, ws3]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or '')
                if len(val_str) > max_len:
                    max_len = len(val_str)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    # Set active sheet to Final Allocation
    wb.active = ws1

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    wb.save(output_path)
    return output_path
