from pydantic import BaseModel, field_validator, model_validator
from app.utils.academic import normalize_data, validate_academic_selection
from app.utils.academic_catalog import get_qualification

class CreateBook(BaseModel):
    title: str
    author: str | None=None
    subject: str
    qualification_id: str
    program_id: str
    board: str
    study_level_id: str
    publication_year: int | None=None
    pdf_path: str


    @field_validator(
        "subject",
        "qualification_id",
        "program_id",
        "board",
        "study_level_id",
        mode="before"
    )

    @classmethod
    def normalize_field(cls, value):
        return normalize_data(value)

    @model_validator(mode="after")
    def relation_checker(self):
        validate_academic_selection(
            self.qualification_id,
            self.program_id,
            self.study_level_id,
            require_study_level=True)
        return self