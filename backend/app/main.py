from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import auth, dashboard, exam, practice, subjects, topics

settings = get_settings()

app = FastAPI(title="Leaving Cert Study App")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # The frontend must be able to read the refreshed token off each response.
    expose_headers=["X-Refresh-Token"],
)

app.include_router(auth.router)
app.include_router(subjects.router)
app.include_router(topics.router)
app.include_router(practice.router)
app.include_router(dashboard.router)
app.include_router(exam.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
