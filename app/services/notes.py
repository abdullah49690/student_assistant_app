from fastapi import UploadFile, HTTPException
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from bson import ObjectId

from app.schema.notes import UploadNotes

from app.database.connection import notes_collection

NOTES_DIR = Path(__file__).resolve().parents[2] / "media" / "notes"

MAX_FILE_SIZE = 10 * 1024 * 1024

async def create_note(
        note_data: UploadNotes,
        pdf_file: UploadFile,
        teacher_id: str):

    # first validate teacher id
    if not ObjectId.is_valid(teacher_id):
        raise HTTPException(
            status_code=400,
            detail= "Invalid teacher id!"
        )

    # 2 Validate file extension

    original_filename = Path(pdf_file.filename or "").name

    if Path(original_filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail= "Only PDF file are allowed!"
        )

    # 3 Read and validate the file
    file_content = await pdf_file.read(MAX_FILE_SIZE + 1)

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF file should not bigger than 10 MB"
        )

    # Check actual PDF signature, not just the extension
    if not file_content.startswith(b"%PDF-"):
        # print("PDF-Header", repr(file_content[:20]))
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    # Generate unique filename
    unique_filename = f"{uuid4().hex}.pdf"

    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    file_location = NOTES_DIR / unique_filename

    # Prepare MongoDB document
    note_document = note_data.model_dump()

    note_document.update({
        "file_path": f"/media/notes/{unique_filename}",
        "original_filename": original_filename,
        "uploaded_by": ObjectId(teacher_id),
        "created_at": datetime.now(timezone.utc)
    })

    # Save file and insert document

    try:
        file_location.write_bytes(file_content)

        result = notes_collection.insert_one(note_document)

    except Exception:
        file_location.unlink(missing_ok=True)
        raise

    return{
        "message": "Note inserted Successfully",
        "note_id": str(result.inserted_id)
    }


def get_teacher_notes(teacher_id: str):

    if not ObjectId.is_valid(teacher_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid teacher ID"
        )

    note_cursor = notes_collection.find({
        "uploaded_by": ObjectId(teacher_id)
    },
    {
        "title":1,
        "subject":1,
        "qualification_id":1,
        "program_id":1,
        "board":1,
        "study_level_id":1,
        "created_at":1
    }
    ).sort("created_at", -1)


    notes = list(note_cursor)

    for note in notes:
         note["_id"] = str(note["_id"])

    return notes


def get_available_notes(student:dict):
    query = {
        "qualification_id": student["qualification_id"],
        "program_id": student["program_id"],
        "board": student["board"],
        "study_level_id": student["study_level_id"]
    }

    note_cursor = notes_collection.find(
        query,
        {
            "title":1,
            "subject":1,
            "qualification_id":1,
            "program_id":1,
            "board":1,
            "study_level_id":1,
            "original_filename":1,
            "created_at":1
        }
        ).sort("created_at", -1)

    notes = list(note_cursor)

    for note in notes:
        note["_id"] = str(note["_id"])

    return notes



def get_notes_pdf_file(note_id: str) -> tuple[Path, str]:

    # Validate mongodb ID
    if not ObjectId.is_valid(note_id):
        raise HTTPException(
            status_code=400,
            detail= "Invalid note ID."
        )

    # Retrieve note metadata
    note = notes_collection.find_one(
        {"_id": ObjectId(note_id)},
        {
            "file_path": 1,
            "original_filename": 1
        }
    )

    if note is None:
        raise HTTPException(
            status_code=404,
            detail= "Note not found!"
        )

    # Retrieve stored PDF path
    stored_path = note.get("file_path")

    if not stored_path:
        raise HTTPException(
            status_code=500,
            detail= "Note file path is missing!"
        )

    # convert stored path into absolute path
    project_root = Path(__file__).resolve().parents[2]

    relative_path = Path(stored_path.lstrip("/\\"))

    file_path = (project_root / relative_path).resolve()

    # Prevent directory traversal

    if not file_path.is_relative_to(NOTES_DIR.resolve()):
        raise HTTPException(
            status_code=500,
            detail= "Invalid stored file path!"
        )

    # Check file existence

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail= "PDF file does not exist!"
        )

    # safely prepare original filename

    original_filename = note.get("original_filename") or file_path.name

    original_filename = Path(str(original_filename).replace("\\", "/")).name

    return file_path, original_filename