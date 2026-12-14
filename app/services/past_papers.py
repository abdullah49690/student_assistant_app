from fastapi import UploadFile, HTTPException
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from bson import ObjectId

from app.schema.past_papers import UploadPastPaper

from app.database.connection import papers_collection

PAST_PAPER_DIR = Path(__file__).resolve().parents[2] / "media"/ "past_papers"

MAX_FILE_SIZE = 10 * 1024 * 1024

async def create_past_paper(
        paper_data: UploadPastPaper,
        pdf_file: UploadFile,
        teacher_id: str):

    # first validate teacher id
    if not ObjectId.is_valid(teacher_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid teacher ID"
        )

    # Validate File Extension

    original_filename = Path(pdf_file.filename or "").name

    if Path(original_filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF File are allowed!"
        )

    # Read and validate file content
    file_content = await pdf_file.read(MAX_FILE_SIZE + 1)

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File bigger than 10-MB not supported!"
        )

    # Check actual pdf file signature

    if not file_content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF File!"
        )

    # Generate unique filename
    unique_filename = f"{uuid4().hex}.pdf"

    PAST_PAPER_DIR.mkdir(parents=True, exist_ok=True)

    file_location = PAST_PAPER_DIR / unique_filename

    # prepare mongodb document

    paper_document = paper_data.model_dump()

    paper_document.update({
        "file_path": f"/media/past_papers/{unique_filename}",
        "origina_filename": original_filename,
        "uploaded_by": ObjectId(teacher_id),
        "created_at": datetime.now(timezone.utc)
    })

    # Save document and insert in mongodb

    try:
        file_location.write_bytes(file_content)

        result = papers_collection.insert_one(paper_document)

    except Exception as error:
        file_location.unlink(missing_ok=True)
        raise

    return{
        "message": "paper added successfully!",
        "id": str(result.inserted_id)
    }


def get_past_papers(teacher_id: str):

    if not ObjectId.is_valid(teacher_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid teacher ID"
        )

    paper_cursor = papers_collection.find({
        "uploaded_by": ObjectId(teacher_id)
    },
    {
        "title":1,
        "subject":1,
        "qualification_id":1,
        "program_id":1,
        "board":1,
        "study_level_id":1,
        "paper_year":1,
        "created_at":1
    }
    ).sort("created_at", -1)


    papers = list(paper_cursor)

    for paper in papers:
         paper["_id"] = str(paper["_id"])

    return papers


def get_available_past_papers(student:dict):
    query = {
        "qualification_id": student["qualification_id"],
        "program_id": student["program_id"],
        "board": student["board"],
        "study_level_id": student["study_level_id"]
    }

    paper_cursor = papers_collection.find(
        query,
        {
            "title":1,
            "subject":1,
            "qualification_id":1,
            "program_id":1,
            "board":1,
            "study_level_id":1,
            "paper_year":1,
            "original_filename":1,
            "created_at":1
        }
        ).sort("created_at", -1)

    papers = list(paper_cursor)

    for paper in papers:
        paper["_id"] = str(paper["_id"])

    return papers