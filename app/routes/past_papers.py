from fastapi.responses import FileResponse
from fastapi import APIRouter, File, Form, Depends, UploadFile
from fastapi import HTTPException
from pydantic import ValidationError
from app.utils.dependencies import require_approved_role
from app.schema.past_papers import UploadPastPaper
from app.services.past_papers import get_past_papers, create_past_paper, get_past_paper_pdf_file, get_available_past_papers

router = APIRouter(
    prefix="/teacher",
    tags=["Teacher Past Papers"]
)

@router.post("/past-papers", status_code=201)
async def upload_past_paper_route(
    subject: str = Form(...),
    qualification_id: str = Form(...),
    program_id: str = Form(...),
    board: str = Form(...),
    study_level_id: str = Form(...),
    paper_year: int = Form(...),

    file: UploadFile = File(...),
    current_user: dict = Depends(require_approved_role("teacher"))):

    try:
        paper_data = UploadPastPaper(
            subject=subject,
            qualification_id=qualification_id,
            program_id=program_id,
            board=board,
            study_level_id=study_level_id,
            paper_year=paper_year
        )

    except ValidationError as error:
        raise HTTPException(
            status_code=422,
            detail= error.errors(
                include_url = False,
                include_context= False
        )
    ) from error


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


@student_router.get("/past-paper/{paper_id}/read")
def read_past_paper_route(
    paper_id: str,
    current_user: dict = Depends(require_approved_role("student"))):

    file_path, original_filename = get_past_paper_pdf_file(paper_id)

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=original_filename,
        content_disposition_type="inline"
    )

@student_router.get("/past-paper/{paper_id}/download")
def download_past_paper_route(
    paper_id: str,
    current_user: dict = Depends(require_approved_role("student"))):

    file_path, original_filename = get_past_paper_pdf_file(paper_id)

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=original_filename,
        content_disposition_type="attachment"
    )

@router.get("/past-paper/{paper_id}/read")
def teacher_read_past_paper_route(
    paper_id: str,
    current_user: dict = Depends(require_approved_role("teacher"))):

    file_path, original_filename = get_past_paper_pdf_file(paper_id)

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=original_filename,
        content_disposition_type="inline"
    )

@router.get("/past-paper/{paper_id}/download")
def teacher_download_past_paper_route(
    paper_id: str,
    current_user: dict = Depends(require_approved_role("teacher"))):

    file_path, original_filename = get_past_paper_pdf_file(paper_id)

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=original_filename,
        content_disposition_type="attachment"
    )