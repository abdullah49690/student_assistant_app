from fastapi import Depends, HTTPException,status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.security import decode_access_token
from app.database.connection import user_collection
from bson import ObjectId

bearer_scheme = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials

    # First decode the token
    user_id = decode_access_token(token)


    if user_id is None or not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers= {"WWW-Authenticate": "Bearer"}
        )


    # Find the user in mongoDB
    current_user = user_collection.find_one(
        {"_id": ObjectId(user_id)},  # 1. Filter (Optional: leave empty {} to get any doc)
        {"password_hash":0} # 2. Projection (Optional: specify which fields to return)
    )



    # check whether the user still exists
    if current_user is None:
        raise HTTPException(
            status_code=404,
            detail= "User not found!"
        )

    # convert ObjectId back into string
    current_user["_id"] = str(current_user["_id"])
    if current_user.get("institute_id") is not None:
        current_user["institute_id"] = str(current_user["institute_id"])

    # return the authenticated user's information

    return current_user


def require_role(*allowed_role: str):

    def role_checker( current_user: dict = Depends(get_current_user)):

        user_role = current_user.get("role")

        if user_role not in allowed_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource!"
            )

        return current_user

    return role_checker


def require_approved_role(*allowed_role: str):

    def role_cheker(current_user: dict = Depends(get_current_user)):

        user_role = current_user.get("role")
        user_verification_status = current_user.get("verification_status")
        if not user_role in allowed_role:
            raise HTTPException(
                status_code=403,
                detail= "You do not have permission to access this resource!"
            )

        if user_verification_status != "approved":
            raise HTTPException(
                status_code=403,
                detail= "You are not approved yet!"
            )

        return current_user

    return role_cheker