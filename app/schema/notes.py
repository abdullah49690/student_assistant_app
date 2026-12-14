from pydantic import BaseModel, field_validator
from app.utils.academic import normalize_data

class UploadNotes(BaseModel):
    title: str
    subject:str
    degree: str
    major: str
    board: str
    study_year: str
    semester: str | None = None


    @field_validator(
        "subject",
        "degree",
        "major",
        "board",
        "study_year",
        "semester",
        mode= "before"
    )

    @classmethod
    def normalize_field(cls, value):
        return normalize_data(value)