from fastapi import FastAPI

from app.api.routes import auth, locus

app = FastAPI(
    title="Prosight Locus API",
    version="0.1.0",
    description="Read-only API for RNACentral locus data.",
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(locus.router, tags=["locus"])
