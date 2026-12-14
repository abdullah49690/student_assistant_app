from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from bson import ObjectId
from app.schema.book import CreateBook
from app.services.book import create_book, read_book, find_all_books, get_book_detail

BOOKS_DIR = (
    Path(__file__).resolve().parents[2]/"media"/"books"
)
router = APIRouter()

@router.post("/books", status_code= 201)
def create_book_route(book: CreateBook):
    conversion = book.model_dump()

    book_id = create_book(conversion)

    return {
        "message": "Book's metadata added successfully",
        "Book_id": book_id
    }

def get_book_pdf_path(book_id: str) -> Path:
    if not ObjectId.is_valid(book_id):
        raise HTTPException(
            status_code=400,
            detail= "Invalid book id"
        )
    book_pdf = read_book(book_id)

    if book_pdf is None:
        raise HTTPException(
            status_code= 404,
            detail="Book not Found!"
        )

    pdf_path = Path(book_pdf["pdf_path"])
    file_path = (BOOKS_DIR.parent.parent / pdf_path).resolve()

    if not file_path.is_relative_to(BOOKS_DIR.resolve()):
        raise HTTPException(
            status_code= 400,
            detail= "Invalid file path!"
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code= 404,
            detail= "PDF does not exist"
        )

    return file_path


@router.get("/book/{book_id}/read")
def read_book_route(book_id:str):

    file_path = get_book_pdf_path(book_id)

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=file_path.name,
        content_disposition_type="inline"
    )


@router.get("/book/{book_id}/download")
def download_book_pdf_route(book_id:str):

    file_path = get_book_pdf_path(book_id)

    return FileResponse(
        path= file_path,
        media_type="application/pdf",
        filename=file_path.name,
        content_disposition_type="attachment"
    )


@router.get("/books", status_code=200)
def get_all_books(
    qualification_id: str | None=None,
    program_id: str | None=None,
    board: str | None=None,
    subject: str | None=None,
    study_level_id: str | None=None,
    search: str | None=None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100)
):


    all_books = find_all_books(
        qualification_id=qualification_id,
        program_id=program_id,
        board=board,
        subject=subject,
        study_level_id=study_level_id,
        search=search,
        page=page,
        limit=limit
    )
    return all_books


@router.get("/book/{book_id}", status_code= 200)
def book_detail_route(book_id):
    if not ObjectId.is_valid(book_id):
        raise HTTPException(
            status_code=400,
            detail= "Invalid book_id"
        )

    book_detail = get_book_detail(book_id)

    if book_detail is None:
        raise HTTPException(
            status_code= 404,
            detail= "Book not found!"
        )

    return book_detail