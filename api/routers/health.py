from fastapi import APIRouter

from database import connect

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    with connect() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}