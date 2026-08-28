import os
import io
from typing import Optional, Any

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.encoders import jsonable_encoder
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

import zipfile
import numpy as np
import pandas as pd

from backend.excel_reader import load_all_excel_files
from backend.validator import validate_inputs, AllocationValidationError
from backend.scoring import calculate_compatibility_scores
from backend.agent import FacultyAllocationAgent
from backend.auth import authenticate_faculty, create_access_token
from input.sample_generator import generate_sample_files


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="AI Faculty-Subject-Section Allocation Agent API",
    version="1.0.0"
)


# ============================================================
# CORS CONFIGURATION
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# DIRECTORIES
# ============================================================

UPLOAD_DIR = "input"
OUTPUT_DIR = "output"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# SAMPLE DATA
# ============================================================

generate_sample_files(UPLOAD_DIR)


# ============================================================
# AI FACULTY ALLOCATION AGENT
# ============================================================

agent_orchestrator = FacultyAllocationAgent()


# ============================================================
# LOGIN API
# ============================================================

@app.post("/api/login")
async def login(
    faculty_id: str = Form(...),
    password: str = Form(...)
):
    """
    Authenticates faculty using Faculty ID and Password.
    """

    # Remove spaces and convert Faculty ID to uppercase
    faculty_id = faculty_id.strip().upper()

    # Validate credentials
    if not authenticate_faculty(faculty_id, password):
        raise HTTPException(
            status_code=401,
            detail="Invalid Faculty ID or Password"
        )

    # Generate JWT token
    token = create_access_token(faculty_id)

    return {
        "success": True,
        "message": "Login successful",
        "faculty_id": faculty_id,
        "token": token
    }


# ============================================================
# JSON SANITIZATION
# ============================================================

def sanitize_for_json(data: Any) -> Any:
    """
    Recursively converts numpy and pandas types
    to standard Python primitives for JSON response.
    """

    if isinstance(data, dict):
        return {
            str(k): sanitize_for_json(v)
            for k, v in data.items()
        }

    elif isinstance(data, (list, tuple, set)):
        return [
            sanitize_for_json(v)
            for v in data
        ]

    elif isinstance(data, (np.integer, np.int64, np.int32)):
        return int(data)

    elif isinstance(data, (np.floating, np.float64, np.float32)):
        return float(data)

    elif isinstance(data, np.ndarray):
        return [
            sanitize_for_json(v)
            for v in data.tolist()
        ]

    elif pd.isna(data):
        return None

    return data


# ============================================================
# SAMPLE DATA API
# ============================================================

@app.post("/api/sample-data")
async def get_sample_files():
    """
    Generates sample Excel files and returns them
    as a ZIP package.
    """

    pref_path = os.path.join(
        UPLOAD_DIR,
        "faculty_preferences.xlsx"
    )

    exp_path = os.path.join(
        UPLOAD_DIR,
        "faculty_experience.xlsx"
    )

    course_path = os.path.join(
        UPLOAD_DIR,
        "course_details.xlsx"
    )

    if (
        not os.path.exists(pref_path)
        or not os.path.exists(exp_path)
        or not os.path.exists(course_path)
    ):
        generate_sample_files(UPLOAD_DIR)

    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(
        zip_buffer,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zip_file:

        zip_file.write(
            pref_path,
            arcname="faculty_preferences.xlsx"
        )

        zip_file.write(
            exp_path,
            arcname="faculty_experience.xlsx"
        )

        if os.path.exists(course_path):
            zip_file.write(
                course_path,
                arcname="course_details.xlsx"
            )

    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={
            "Content-Disposition":
                "attachment; filename=faculty_sample_excel_files.zip"
        }
    )


# ============================================================
# VALIDATION API
# ============================================================

@app.post("/api/validate")
async def validate_allocation_request(
    num_sections: int = Form(...),
    num_subjects: int = Form(...),
    sections_per_faculty: int = Form(...),
    max_subjects_per_faculty: int = Form(...),
    dean_max_sections: int = Form(2),
    hod_max_sections: int = Form(3),
    high_exp_threshold: float = Form(8.0),
    pref_file: Optional[UploadFile] = File(None),
    exp_file: Optional[UploadFile] = File(None),
    course_file: Optional[UploadFile] = File(None)
):
    """
    Validates uploaded Excel files and configuration inputs.
    Returns preview summary if valid,
    or clear error list if invalid.
    """

    try:

        pref_src = (
            pref_file.file
            if pref_file
            else os.path.join(
                UPLOAD_DIR,
                "faculty_preferences.xlsx"
            )
        )

        exp_src = (
            exp_file.file
            if exp_file
            else os.path.join(
                UPLOAD_DIR,
                "faculty_experience.xlsx"
            )
        )

        course_src = (
            course_file.file
            if course_file
            else (
                os.path.join(
                    UPLOAD_DIR,
                    "course_details.xlsx"
                )
                if os.path.exists(
                    os.path.join(
                        UPLOAD_DIR,
                        "course_details.xlsx"
                    )
                )
                else None
            )
        )

        # Load Excel data
        pref_df, exp_df, course_df = load_all_excel_files(
            pref_src,
            exp_src,
            course_src
        )

        # Validate input
        val_summary = validate_inputs(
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

        return JSONResponse(
            content=jsonable_encoder(
                sanitize_for_json(
                    {
                        "success": True,
                        "message":
                            "Data & constraint validation passed successfully!",
                        "summary": val_summary
                    }
                )
            )
        )

    except AllocationValidationError as e:

        return JSONResponse(
            status_code=400,
            content=jsonable_encoder(
                sanitize_for_json(
                    {
                        "success": False,
                        "error_type": "ValidationError",
                        "message": e.message,
                        "details": e.details
                    }
                )
            )
        )

    except Exception as e:

        return JSONResponse(
            status_code=500,
            content=jsonable_encoder(
                sanitize_for_json(
                    {
                        "success": False,
                        "error_type": "SystemError",
                        "message": str(e)
                    }
                )
            )
        )


# ============================================================
# FACULTY ALLOCATION API
# ============================================================

@app.post("/api/allocate")
async def run_allocation(
    num_sections: int = Form(...),
    num_subjects: int = Form(...),
    sections_per_faculty: int = Form(...),
    max_subjects_per_faculty: int = Form(...),
    dean_max_sections: int = Form(2),
    hod_max_sections: int = Form(3),
    high_exp_threshold: float = Form(8.0),

    weight_pref: float = Form(0.40),
    weight_exp: float = Form(0.30),
    weight_skill: float = Form(0.20),
    weight_qual: float = Form(0.10),

    pref_file: Optional[UploadFile] = File(None),
    exp_file: Optional[UploadFile] = File(None),
    course_file: Optional[UploadFile] = File(None)
):
    """
    Runs the full allocation pipeline:

    Validation
        ↓
    Compatibility Scoring
        ↓
    OR-Tools Optimization
        ↓
    Excel Export
        ↓
    AI Explanation
    """

    try:

        # ----------------------------------------------------
        # Input files
        # ----------------------------------------------------

        pref_src = (
            pref_file.file
            if pref_file
            else os.path.join(
                UPLOAD_DIR,
                "faculty_preferences.xlsx"
            )
        )

        exp_src = (
            exp_file.file
            if exp_file
            else os.path.join(
                UPLOAD_DIR,
                "faculty_experience.xlsx"
            )
        )

        course_src = (
            course_file.file
            if course_file
            else (
                os.path.join(
                    UPLOAD_DIR,
                    "course_details.xlsx"
                )
                if os.path.exists(
                    os.path.join(
                        UPLOAD_DIR,
                        "course_details.xlsx"
                    )
                )
                else None
            )
        )

        # ----------------------------------------------------
        # Compatibility weights
        # ----------------------------------------------------

        custom_weights = {
            "preference": weight_pref,
            "experience": weight_exp,
            "skill": weight_skill,
            "qualification": weight_qual
        }

        # ----------------------------------------------------
        # Output file
        # ----------------------------------------------------

        output_path = os.path.join(
            OUTPUT_DIR,
            "faculty_allocation.xlsx"
        )

        # ----------------------------------------------------
        # Run AI allocation agent
        # ----------------------------------------------------

        result = agent_orchestrator.run_pipeline(
            pref_file_source=pref_src,
            exp_file_source=exp_src,
            num_sections=num_sections,
            num_subjects=num_subjects,
            sections_per_faculty=sections_per_faculty,
            max_subjects_per_faculty=max_subjects_per_faculty,
            course_file_source=course_src,
            dean_max_sections=dean_max_sections,
            hod_max_sections=hod_max_sections,
            high_exp_threshold=high_exp_threshold,
            weights=custom_weights,
            output_excel_path=output_path
        )

        return JSONResponse(
            content=jsonable_encoder(
                sanitize_for_json(result)
            )
        )

    except AllocationValidationError as e:

        return JSONResponse(
            status_code=400,
            content=jsonable_encoder(
                sanitize_for_json(
                    {
                        "success": False,
                        "error_type": "ValidationError",
                        "message": e.message,
                        "details": e.details
                    }
                )
            )
        )

    except Exception as e:

        return JSONResponse(
            status_code=500,
            content=jsonable_encoder(
                sanitize_for_json(
                    {
                        "success": False,
                        "error_type": "AllocationError",
                        "message": str(e)
                    }
                )
            )
        )


# ============================================================
# DOWNLOAD ALLOCATION EXCEL
# ============================================================

@app.get("/api/download/faculty_allocation.xlsx")
async def download_allocation_excel():
    """
    Downloads the generated faculty_allocation.xlsx file.
    """

    file_path = os.path.join(
        OUTPUT_DIR,
        "faculty_allocation.xlsx"
    )

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="Allocation Excel file has not been generated yet."
        )

    return FileResponse(
        path=file_path,
        filename="faculty_allocation.xlsx",
        media_type=(
            "application/"
            "vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        headers={
            "Content-Disposition":
                "attachment; filename=faculty_allocation.xlsx",
            "Cache-Control": "no-cache"
        }
    )


# ============================================================
# FRONTEND STATIC FILES
# ============================================================

frontend_dir = os.path.abspath("frontend")

if os.path.exists(frontend_dir):

    app.mount(
        "/static",
        StaticFiles(directory=frontend_dir),
        name="static"
    )


# ============================================================
# MAIN PAGE
# ============================================================

@app.get("/")
async def serve_index():

    index_file = os.path.join(
        frontend_dir,
        "index.html"
    )

    if os.path.exists(index_file):

        return FileResponse(index_file)

    return {
        "message": "Frontend index.html not found"
    }