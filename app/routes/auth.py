from fastapi import APIRouter
from app.schema.auth import UserSignup, UserResponse
from app.services.auth import create_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/signup", response_model=UserResponse, status_code=201)
def create_signup_route(User: UserSignup):
    user_signup = create_user(User)
    return user_signup
