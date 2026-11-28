from pydantic import BaseModel

class CreateBook(BaseModel):
    title: str
    author: str | None=None
    subject: str
    degree: str
    major: str
    board: str
    study_year: str | None=None
    semester: str | None=None
    publication_year: int | None=None
    pdf_path: str