from pydantic import BaseModel, field_validator, model_validator, Field
from app.utils.academic import normalize_data, validate_academic_selection

class UploadPastPaper(BaseModel):
    title: str
    subject: str
    qualification_id :str
    program_id: str
    board: str
    study_level_id: str
    paper_year: int = Field(ge=1900)


    @field_validator(
        "subject",
        "qualification_id",
        "program_id",
        "board",
        "study_level_id",
        mode="before"
    )

    @classmethod
    def normalize_fields(cls, value):
        return normalize_data(value)


    @model_validator(mode="after")
    def validate_academic_relation(self):
        validate_academic_selection(
            self.qualification_id,
            self.program_id,
            self.study_level_id,
            require_study_level=True
        )
        return self

