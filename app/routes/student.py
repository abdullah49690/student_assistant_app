from fastapi import HTTPException
from fastapi import APIRouter
from bson import ObjectId
from app.schema.student import StudentCreate
from app.services.student import create_student
from app.schema.student import StudentResponse, StudentUpdate
from app.services.student import fetch_std_byid, student_update, student_delete


router = APIRouter()

@router.post("/student", status_code=201)
def create_student_route(student:StudentCreate):
    student_data = student.model_dump()

    student_id = create_student(student_data)

    return {
        "message": "Student created successfully",
        "student_id": student_id
    }


@router.get("/student/{student_id}", response_model= StudentResponse)
def fetch_std_route(student_id: str):
    print("Received_id: ", repr(student_id))
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code = 400,
            detail = "Invalid student id."
        )

    student = fetch_std_byid(student_id)

    if student is None:
        raise HTTPException(
            status_code = 404,
            detail = "Student not found!"
        )

    return student

@router.patch("/student/{student_id}", status_code=200)
def update_student(student_id: str, student:StudentUpdate):
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code= 400,
            detail= "Invalid student id"
        )

    into_dict = student.model_dump(exclude_unset= True)
    print(into_dict)
    if not into_dict :
        raise HTTPException(
            status_code= 400,
            detail= "details should not be an empty."
        )

    update_data = student_update(student_id, into_dict)
    if update_data.matched_count >0:
        return f"{update_data.matched_count} student updated successfully!"

    if update_data.matched_count == 0:
        raise HTTPException(
            status_code= 404,
            detail= "Student does not exist, please verify student id."
        )
    return update_data


@router.delete("/student/{student_id}", status_code=204)
def delete_student_route(student_id:str):
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code= 400,
            detail= "Wrong student id"
        )

    deletion = student_delete(student_id)
    if deletion.deleted_count >0:
        return "Student deleted successfully!"

    if deletion.deleted_count == 0:
        raise HTTPException(
            status_code= 404,
            detail= "Student Does not exist!"
        )