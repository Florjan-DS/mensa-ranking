import psycopg
from argon2 import PasswordHasher
from fastapi import APIRouter, HTTPException

from database import connect
from schemas import User, UserCreate

router = APIRouter(prefix="/users", tags=["users"])

password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Return an Argon2 hash of the password with a random salt inside."""
    return password_hasher.hash(password)


@router.post("", response_model=User, status_code=201)
def create_user(user: UserCreate):
    """Register a new user and store only the password hash."""
    try:
        with connect() as conn:
            return conn.execute(
                "INSERT INTO users (username, hashed_password) "
                "VALUES (%s, %s) RETURNING id, username",
                (user.username, hash_password(user.password)),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Username already taken")
