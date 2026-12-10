from fastapi import APIRouter, File, Form, Depends, UploadFile
from app.utils.dependencies import require_approved_role
from app.services.notes import create_note,get_teacher_notes, get_available_notes
from app.schema.notes import UploadNotes

router = APIRouter(
    prefix="/teacher",
    tags= ["Teacher notes"]
)

@router.post("/notes")
async def upload_notes_route(
    title: str = Form(...),
    subject: str = Form(...),
    degree: str = Form(...),
    major: str = Form(...),
    board:  str = Form(...),
    study_year: str = Form(...),
    semester: str | None = Form(None),

    file: UploadFile = File(...),
    current_user: dict = Depends(require_approved_role("teacher"))
):
    note_data = UploadNotes(
        title=title,
        subject=subject,
        degree=degree,
        major=major,
        board=board,
        study_year=study_year,
        semester=semester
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
