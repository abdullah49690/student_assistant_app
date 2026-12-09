from fastapi import APIRouter, Depends

from app.utils.dependencies import require_role
from app.services.auth import get_pending_teacher

router = APIRouter(
    prefix= "institute",
    tags= ["Institute_tag"]
)

@router.get("/teacher/pending")
def pending_teacher_route(current_user: dict = Depends(require_role("institute"))):
    return get_pending_teacher(current_user["_id"])