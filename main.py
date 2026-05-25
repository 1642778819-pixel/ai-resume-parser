"""
AI Resume Auto-Parse & Fill System - FastAPI Entry Point
"""
import os
import shutil
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from utils.document_parser import extract_text_from_file
from services.llm_service import parse_resume_to_json

app = FastAPI(title="AI Resume Parser")

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/")
async def root():
    """Redirect to the main page"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/index.html")


@app.post("/api/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    """
    Receive uploaded resume file, extract text, call DeepSeek to parse to JSON,
    and return structured data.
    """
    # Validate file type
    filename = file.filename or "resume"
    ext = Path(filename).suffix.lower()
    if ext not in (".pdf", ".docx", ".doc", ".txt"):
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Please upload PDF, DOCX, or TXT files."
        )

    # Save uploaded file
    file_path = UPLOAD_DIR / filename
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Extract text from file
    try:
        text = extract_text_from_file(str(file_path))
        if not text or not text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the file. The file may be empty or contain only images.")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse file: {str(e)}")

    # Call DeepSeek to parse into structured JSON
    try:
        result = parse_resume_to_json(text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI parsing failed: {str(e)}")

    return JSONResponse(content=result)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
