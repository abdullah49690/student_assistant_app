from fastapi import APIRouter, File, Form, Depends, UploadFile
from app.utils.dependencies import require_approved_role
from app.schema.past_papers import UploadPastPaper
from app.services.past_papers import get_past_papers, create_past_paper, get_available_past_papers

router = APIRouter(
    prefix="/teacher",
    tags=["Teacher Past Papers"]
)

@router.post("/past-papers", status_code=201)
async def upload_past_paper_route(
    title: str = Form(...),
    subject: str = Form(...),
    qualification_id: str = Form(...),
    program_id: str = Form(...),
    board: str = Form(...),
    study_level_id: str = Form(...),
    paper_year: int = Form(...),

    file: UploadFile = File(...),
    current_user: dict = Depends(require_approved_role("teacher"))):

    paper_data = UploadPastPaper(
        title=title,
        subject=subject,
        qualification_id=qualification_id,
        program_id=program_id,
        board=board,
        study_level_id=study_level_id,
        paper_year=paper_year
    )

    return await create_past_paper(
        paper_data,
        file,
        current_user["_id"]
    )

@router.get("/uploaded-papers")
def get_past_papers_route(current_user:dict = Depends(require_approved_role("teacher"))):
    return get_past_papers(current_user["_id"])


student_router = APIRouter(
    prefix="/student",
    tags=["Student Past Papers"]
)

@student_router.get("/past-papers")
def browse_past_paper(current_user:dict = Depends(require_approved_role("student"))):
    return get_available_past_papers(current_user)
