import os
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

from pwdlib import PasswordHash
load_dotenv()

SECRET_KEY = os.getenv("JWT_secret_key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60*24

if not SECRET_KEY:
    raise ValueError("Secret key not provided!")

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password:str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(user_id:str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": user_id,
        "exp": expire
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def decode_access_token(token:str) -> str | None:

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if not user_id:
            print("JWT decoded, but sub is missing!")
            return None

        return user_id

    except jwt.InvalidTokenError as exc:
        print("JWT Decoding error!", repr(exc))
        return None