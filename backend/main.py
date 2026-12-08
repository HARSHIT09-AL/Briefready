from backend.routes.auth import router as auth_router
from fastapi import FastAPI
from backend.routes.analysis import router as analysis_router
from backend.routes.projects import router as projects_router

app = FastAPI(
    title="BriefReady API",
    description="AI-powered project requirement analysis",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to BriefReady API",
        "status": "running"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

app.include_router(analysis_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(projects_router, prefix="/api")