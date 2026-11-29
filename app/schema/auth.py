from pydantic import BaseModel, EmailStr, Field, model_validator, field_validator
from typing import Literal

class UserSignup(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    role: Literal["student", "teacher", "institute"]

    @field_validator("password")
    @classmethod
    def password_not_blank(cls, value:str) -> str:
        if not value.strip():
            raise ValueError("Password shouldn't be empty or just white spaces.")
        return value


    @field_validator("name", "degree", "major", "board", "study_year", "designation",
                     "institute_id", "registration_number", mode="before")

    @classmethod
    def empty_string_to_none(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None

        return value


    # student-specific
    degree: str | None = None
    major: str | None = None
    board: str | None = None
    study_year: str | None = None


    # Teacher-specific
    designation: str | None = None
    institute_id: str | None = None


    # Institute-specific
    registration_number: str | None = None


    @model_validator(mode="after")
    def validate_role_field(self):
        if self.role == "student":
            required_fields = [
                self.degree,
                self.major,
                self.board,
                self.study_year
            ]
            forbidden_fields = [self.designation, self.institute_id, self.registration_number]
            if any(field is not None for field in forbidden_fields):
                raise ValueError("Student cannot provide teacher's information")


        elif self.role == "teacher":
            required_fields = [
                self.designation,
                self.institute_id
            ]
            forbidden_fields = [
                self.degree, self.major, self.board, self.study_year, self.registration_number
            ]
            if any(field is not None for field in forbidden_fields):
                raise ValueError("Teacher must provide just his/her own information.")

        elif self.role == "institute":
            required_fields = [
                self.registration_number
            ]
            forbidden_fields = [self.degree, self.major, self.board, self.study_year, self.designation, self.institute_id]
            if any(field is not None for field in forbidden_fields):
                raise ValueError("Institute just provide registration number")

        if any(not value or not value.strip() for value in required_fields):
            raise ValueError(
                f"Required field are missing for role {self.role}"
            )

        return self



class UserLogin(BaseModel):
    email: EmailStr
    password:str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id:str
    name:str
    email:str
    role: str
    verification_status: str