from fastapi import Depends
from fastapi import APIRouter
from app.schema.auth import UserSignup, UserResponse, TokenResponse, UserLogin
from app.services.auth import create_user, user_login
from app.utils.dependencies import get_current_user, require_role


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/signup", response_model=UserResponse, status_code=201)
def create_signup_route(User: UserSignup):
    user_signup = create_user(User)
    return user_signup

@router.post("/login", response_model=TokenResponse, status_code=200)
def create_login_route(user: UserLogin):
    return user_login(user)


@router.get("/me")
def get_my_account(current_user = Depends(get_current_user)):

    return current_user

@router.get("/test_student_access")
def student_sccess(current_user: dict = Depends(require_role("student"))):
    return{
        "message": "Student access granted",
        "role": current_user["role"]}



@router.get("/test_teacher_access")
def teacher_access(current_user: dict = Depends(require_role("teacher"))):
    return{
        "message": "Teacher access granted",
        "role": current_user["role"]
    }


@router.get("/multiuser_access")
def multi_user(current_user: dict = Depends(require_role("teacher", "student"))):
    return{
        "message": "Access granted",
        "role": f"Your role is {current_user["role"]}"
    }