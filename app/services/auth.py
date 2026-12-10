from typing import Any
from bson import ObjectId
from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app.database.connection import user_collection
from app.schema.auth import UserSignup, UserResponse, UserLogin, TokenResponse
from app.utils.security import hash_password, verify_password, create_access_token

def create_user(user: UserSignup) -> UserResponse:
    # First normalize the email
    email = str(user.email.strip().lower())
    # First of all check email duplication
    existing_user = user_collection.find_one({"email": email})
    if existing_user:
        raise HTTPException(
            status_code=409,
            detail= "This email has already used, Please try different."
        )
    # Here we check the role
    if user.role == "student":
        verification_status = "approved"
    else:
        verification_status = "pending"
    # Here we check teacher's valid institiute id
    if user.role == "teacher":
        if not ObjectId.is_valid(user.institute_id):
            raise HTTPException(
                status_code=400,
                detail="Invalid institute id"
            )

        institute_id = ObjectId(user.institute_id)

        check_id = user_collection.find_one({
            "_id": institute_id,
            "role": "institute",
            "verification_status": "approved"
        })

        if not check_id:
            raise HTTPException(
                status_code=404,
                detail=f"Institute with {institute_id} ID doesn't exist! \n Maybe it is not approved yet!"
            )

    user_data: dict[str, Any] = {
            "name": user.name,
            "email": email,
            "password_hash": hash_password(user.password),
            "role": user.role,
            "verification_status": verification_status
    }


    if user.role == "student":
        assert user.degree is not None
        assert user.major is not None
        assert user.board is not None
        assert user.study_year is not None

        user_data.update({
            "degree": user.degree,
            "major": user.major,
            "board": user.board,
            "study_year": user.study_year})



    elif user.role == "teacher":
        assert user.designation is not None

        user_data.update({
            "designation": user.designation,
            "institute_id": institute_id
            })


    elif user.role == "institute":
        assert user.registration_number is not None

        user_data.update({
            "registration_number": user.registration_number
            })

    try:
        result = user_collection.insert_one(user_data)
        user_id = str(result.inserted_id)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Email already exists!"
        )

    return UserResponse(
        id = user_id,
        name= user.name,
        email= user.email,
        role= user.role,
        verification_status= verification_status
        )


def user_login(user: UserLogin) -> TokenResponse:
    # Normalize the email
    email = str(user.email).strip().lower()

    check_user = user_collection.find_one(
        {"email":email},
        {"password_hash":1, "verification_status":1}
    )
    # assert check_user

    if not check_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    user_id = str(check_user["_id"])
    # user_status = check_user["verification_status"]
    user_password = check_user["password_hash"]


    password_check = verify_password(user.password, user_password)

    if password_check == False:
        raise HTTPException(
            status_code=401,
            detail="Invalid password!"
            )

    # if user_status != "approved":
    #     raise HTTPException(
    #         status_code=403,
    #         detail= "You are not approved yet!"
    #     )

    access_token = create_access_token(user_id)

    return TokenResponse(
        access_token=access_token

    )


def get_pending_teacher(institute_id: ObjectId):

    pending_teacher = user_collection.find(
        {
            "role": "teacher",
            "institute_id":institute_id,
            "verification_status": "pending"
        },
        {
            "name":1,
            "email":1,
            "designation":1,
            "verification_status":1
        }
    ).sort("name",1)


    teachers= list(pending_teacher)

    for teacher in teachers:
        teacher["_id"] = str(teacher["_id"])


    return teachers


def approve_teacher(
        institute_id: ObjectId,
        teacher_id: str
    ):
    if not ObjectId.is_valid(teacher_id):
        raise HTTPException(
            status_code=400,
            detail= "Invalid teacher ID"
        )


    result = user_collection.update_one(
        {
            "_id": ObjectId(teacher_id),
            "role": "teacher",
            "institute_id": institute_id,
            "verification_status": "pending"
        },
        {
            "$set": {"verification_status": "approved"}
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail= "No pending teacher found for this institute"
        )

    return{
        "message": "Teacher approved successfully!"
    }


def reject_teacher(institute_id: ObjectId, teacher_id:str):
    if not ObjectId.is_valid(teacher_id):
        raise HTTPException(
            status_code=400,
            detail= "Invalid teacher ID"
        )

    result = user_collection.update_one(
        {
            "_id": ObjectId(teacher_id),
            "role": "teacher",
            "institute_id": institute_id,
            "verification_status": "pending"
        },
        {
            "$set":{"verification_status":"rejected"}
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="No pending teacher found for this institute"
        )

    return{
        "message": "Teacher has been rejected!"
    }

def request_again(teacher_id: str):
    if not ObjectId.is_valid(teacher_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid teacher ID"
        )

    get_teacher = user_collection.update_one(
        {
            "_id": ObjectId(teacher_id),
            "role": "teacher",
            "verification_status": "rejected"
        },
        {
            "$set": {"verification_status": "pending"}
        })

    if get_teacher.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="You are not on rejected state!"
        )

    return{
        "message": "Your request has been submitted successfully!"
    }
