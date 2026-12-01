from fastapi import FastAPI

from routers import health, dishes, menu, users, ratings

app = FastAPI(
    title="Mensa Ranking API",
    description="Students rate dishes of the Mensa Schwentine (HAW Kiel)",
)

app.include_router(health.router)
app.include_router(dishes.router)
app.include_router(menu.router)
app.include_router(users.router)
app.include_router(ratings.router)