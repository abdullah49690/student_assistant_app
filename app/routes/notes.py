from fastapi.responses import FileResponse
from fastapi import APIRouter, File, Form, Depends, UploadFile
from app.utils.dependencies import require_approved_role
from app.services.notes import create_note,get_teacher_notes, get_available_notes
from app.schema.notes import UploadNotes
from app.services.notes import get_notes_pdf_file

router = APIRouter(
    prefix="/teacher",
    tags= ["Teacher notes"]
)

@router.post("/notes")
async def upload_notes_route(
    title: str = Form(...),
    subject: str = Form(...),
    qualification_id: str = Form(...),
    program_id: str = Form(...),
    board:  str = Form(...),
    study_level_id: str = Form(...),


    file: UploadFile = File(...),
    current_user: dict = Depends(require_approved_role("teacher"))
):
    note_data = UploadNotes(
        title=title,
        subject=subject,
        qualification_id=qualification_id,
        program_id=program_id,
        board=board,
        study_level_id=study_level_id
    )


    return await create_note(
        note_data,
        file,
        current_user["_id"]
    )

@router.get("/uploaded_notes")
def uploaded_notes_route(current_user:dict = Depends(require_approved_role("teacher"))):

    return get_teacher_notes(current_user["_id"])


student_router = APIRouter(
    prefix="/student",
    tags=["student_notes"]
)

@student_router.get("/notes")
def browse_notes(current_user: dict = Depends(require_approved_role("student"))):
    return get_available_notes(current_user)


@student_router.get("/notes/{note_id}/read")
def read_note_route(
    note_id: str,
    current_user: dict = Depends(require_approved_role("student"))):

    file_path, original_filename = get_notes_pdf_file(note_id)

    return FileResponse(
        path= file_path,
        media_type = "application/pdf",
        filename= original_filename,
        content_disposition_type= "inline"
    )

@student_router.get("/notes/{note_id}/download")
def download_note_route(
    note_id: str,
    current_user: dict = Depends(require_approved_role("student"))):

    file_path, original_filename = get_notes_pdf_file(note_id)

    return FileResponse(
        path=file_path,
        media_type= "application/pdf",
        filename= original_filename,
        content_disposition_type= "attachment"
    )

@router.get("/notes/{note_id}/read")
def teacher_read_note_route(
    note_id: str,
    current_user: dict = Depends(require_approved_role("teacher"))):

    file_path, original_filename = get_notes_pdf_file(note_id)

    return FileResponse(
        path=file_path,
        media_type= "application/pdf",
        filename= original_filename,
        content_disposition_type= "inline"
    )

@router.get("/notes/{note_id}/download")
def teacher_download_route(
    note_id: str,
    current_user: dict = Depends(require_approved_role("teacher"))):

    file_path, original_filename = get_notes_pdf_file(note_id)

    return FileResponse(
        path= file_path,
        media_type= "application/pdf",
        filename= original_filename,
        content_disposition_type= "attachment"
    )