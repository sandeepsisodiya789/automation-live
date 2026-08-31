from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.scan import router as scan_router

app = FastAPI(
    title="Automation Live",
    description="Automated Web Security & Technology Intelligence Platform",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://automation-live.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scan_router)


@app.get("/")
def root():
    return {
        "project": "Automation Live",
        "status": "online",
        "version": "0.1.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
