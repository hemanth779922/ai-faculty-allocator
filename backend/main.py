import os
import io
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.encoders import jsonable_encoder
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import zipfile

from backend.excel_reader import load_both_excel_files
from backend.validator import validate_inputs, AllocationValidationError
from backend.scoring import calculate_compatibility_scores
from backend.agent import FacultyAllocationAgent
from input.sample_generator import generate_sample_files

app = FastAPI(title="AI Faculty-Subject-Section Allocation Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store persistent upload paths
UPLOAD_DIR = "input"
OUTPUT_DIR = "output"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Ensure sample files exist
generate_sample_files(UPLOAD_DIR)

agent_orchestrator = FacultyAllocationAgent()

@app.post("/api/sample-data")
async def get_sample_files():
    """Generates sample Excel files and returns them as a zip package."""
    pref_path = os.path.join(UPLOAD_DIR, "faculty_preferences.xlsx")
    exp_path = os.path.join(UPLOAD_DIR, "faculty_experience.xlsx")
    
    if not os.path.exists(pref_path) or not os.path.exists(exp_path):
        generate_sample_files(UPLOAD_DIR)

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.write(pref_path, arcname="faculty_preferences.xlsx")
        zip_file.write(exp_path, arcname="faculty_experience.xlsx")
    
    zip_buffer.seek(0)
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=faculty_sample_excel_files.zip"}
    )

@app.post("/api/validate")
async def validate_allocation_request(
    num_sections: int = Form(...),
    num_subjects: int = Form(...),
    sections_per_faculty: int = Form(...),
    max_subjects_per_faculty: int = Form(...),
    pref_file: Optional[UploadFile] = File(None),
    exp_file: Optional[UploadFile] = File(None)
):
    """
    Validates uploaded Excel files and configuration inputs.
    Returns preview summary if valid, or clear error list if invalid.
    """
    try:
        # Determine source files (uploaded or sample fallback)
        pref_src = pref_file.file if pref_file else os.path.join(UPLOAD_DIR, "faculty_preferences.xlsx")
        exp_src = exp_file.file if exp_file else os.path.join(UPLOAD_DIR, "faculty_experience.xlsx")

        pref_df, exp_df = load_both_excel_files(pref_src, exp_src)
        
        val_summary = validate_inputs(
            pref_df=pref_df,
            exp_df=exp_df,
            num_sections=num_sections,
            num_subjects=num_subjects,
            sections_per_faculty=sections_per_faculty,
            max_subjects_per_faculty=max_subjects_per_faculty
        )

        return JSONResponse(content=jsonable_encoder({
            "success": True,
            "message": "Data & constraint validation passed successfully!",
            "summary": val_summary
        }))
    except AllocationValidationError as e:
        return JSONResponse(status_code=400, content=jsonable_encoder({
            "success": False,
            "error_type": "ValidationError",
            "message": e.message,
            "details": e.details
        }))
    except Exception as e:
        return JSONResponse(status_code=500, content=jsonable_encoder({
            "success": False,
            "error_type": "SystemError",
            "message": str(e)
        }))

@app.post("/api/allocate")
async def run_allocation(
    num_sections: int = Form(...),
    num_subjects: int = Form(...),
    sections_per_faculty: int = Form(...),
    max_subjects_per_faculty: int = Form(...),
    weight_pref: float = Form(0.40),
    weight_exp: float = Form(0.30),
    weight_skill: float = Form(0.20),
    weight_qual: float = Form(0.10),
    pref_file: Optional[UploadFile] = File(None),
    exp_file: Optional[UploadFile] = File(None)
):
    """
    Runs the full allocation pipeline: Validation -> Scoring -> OR-Tools Optimization -> Excel Export -> AI Explanation.
    """
    try:
        pref_src = pref_file.file if pref_file else os.path.join(UPLOAD_DIR, "faculty_preferences.xlsx")
        exp_src = exp_file.file if exp_file else os.path.join(UPLOAD_DIR, "faculty_experience.xlsx")

        custom_weights = {
            "preference": weight_pref,
            "experience": weight_exp,
            "skill": weight_skill,
            "qualification": weight_qual
        }

        output_path = os.path.join(OUTPUT_DIR, "faculty_allocation.xlsx")

        result = agent_orchestrator.run_pipeline(
            pref_file_source=pref_src,
            exp_file_source=exp_src,
            num_sections=num_sections,
            num_subjects=num_subjects,
            sections_per_faculty=sections_per_faculty,
            max_subjects_per_faculty=max_subjects_per_faculty,
            weights=custom_weights,
            output_excel_path=output_path
        )

        return JSONResponse(content=jsonable_encoder(result))
    except AllocationValidationError as e:
        return JSONResponse(status_code=400, content=jsonable_encoder({
            "success": False,
            "error_type": "ValidationError",
            "message": e.message,
            "details": e.details
        }))
    except Exception as e:
        return JSONResponse(status_code=500, content=jsonable_encoder({
            "success": False,
            "error_type": "AllocationError",
            "message": str(e)
        }))

@app.get("/api/download/faculty_allocation.xlsx")
async def download_allocation_excel():
    """Downloads the generated faculty_allocation.xlsx file."""
    file_path = os.path.join(OUTPUT_DIR, "faculty_allocation.xlsx")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Allocation Excel file has not been generated yet.")
    return FileResponse(
        path=file_path,
        filename="faculty_allocation.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=faculty_allocation.xlsx",
            "Cache-Control": "no-cache"
        }
    )

# Serve Frontend static assets
frontend_dir = os.path.abspath("frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
async def serve_index():
    index_file = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Frontend index.html not found"}
