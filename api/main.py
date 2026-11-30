from fastapi import FastAPI

from routers import health

app = FastAPI(
    title="Mensa Ranking API",
    description="Students rate dishes of the Mensa Schwentine (HAW Kiel)",
)

app.include_router(health.router)