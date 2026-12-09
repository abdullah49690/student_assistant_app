from pydantic import BaseModel

class UploadNotes(BaseModel):
    title: str
    subject:str
    degree: str
    major: str
    board: str
    study_year: str
    semester: str | None = None