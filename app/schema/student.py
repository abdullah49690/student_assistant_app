from pydantic import BaseModel

class StudentCreate(BaseModel):
    name: str
    email: str
    age: int


class StudentResponse(BaseModel):
    id:str
    name:str
    email:str
    age:int


class StudentUpdate(BaseModel):
    name: str | None = None
    email:str | None = None
    age: int  | None = None
