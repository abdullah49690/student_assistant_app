from fastapi import APIRouter
from app.schema.auth import UserSignup, UserResponse, TokenResponse, UserLogin
from app.services.auth import create_user, user_login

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
