from fastapi import APIRouter, HTTPException
from app.utils.academic_catalog import ACADEMIC_CATALOG, get_qualification

router = APIRouter(
    prefix= "/academic",
    tags=["Academic Catalog"]
)

@router.get("/qualification")
def get_qualification_route():
    catalog = ACADEMIC_CATALOG["qualifications"]

    return [
        {
            "id": qualification_id,
            "label": details["label"],
            "study_system": details["study_system"]
        }
        for qualification_id, details in catalog.items()
    ]

@router.get("/qualification/{qualification_id}")
def get_qualification_by_id(qualification_id: str):
    result = get_qualification(qualification_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail= "Sorry! we are not supporting this degree program."
        )
    return result