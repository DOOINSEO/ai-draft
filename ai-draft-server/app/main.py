import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin_inquiries import router as admin_inquiry_router
from app.api.draft import router as draft_router
from app.api.public_inquiries import router as public_inquiry_router


app = FastAPI(
    title="AI Draft Server",
    description="AI draft generation MVP server",
    version="0.1.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(draft_router)
app.include_router(public_inquiry_router)
app.include_router(admin_inquiry_router)


@app.get("/")
async def root():
    return {"message": "AI Draft Server is running"}


@app.get("/health")
async def health():
    return {"status": "ok"}
