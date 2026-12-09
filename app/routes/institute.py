from fastapi import APIRouter, Depends
from bson import ObjectId

from app.utils.dependencies import require_approved_role, require_role
from app.services.auth import get_pending_teacher, approve_teacher, reject_teacher

router = APIRouter(
    prefix= "/institute",
    tags= ["Institute"]
)

@router.get("/teacher/pending")
def pending_teacher_route(current_user: dict = Depends(require_approved_role("institute"))):
    return get_pending_teacher(ObjectId(current_user["_id"]))

@router.get("/teacher/{teacher_id}/approve")
def approve_teacher_route(
    teacher_id: str,
    current_user: dict = Depends(require_approved_role("institute"))):

    return approve_teacher(ObjectId(current_user["_id"]), teacher_id)

@router.get("/teacher/{teacher_id}/reject")
def rejected_teacher_route(
    teacher_id:str,
    current_user: dict = Depends(require_approved_role("institute"))):

    return reject_teacher(ObjectId(current_user["_id"]), teacher_id)

