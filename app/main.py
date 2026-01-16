from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.db import init_db, close_db
from app.routers import taskboard_router, task_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print(f"Starting {settings.api_title} API...")
    init_db()
    print("Application ready")

    yield

    # Shutdown
    print("Shutting down application...")
    close_db()
    print("Application closed")


# Create FastAPI application
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.description,
    lifespan=lifespan
)

# CORS middleware - allows frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(task_router.router)
app.include_router(taskboard_router.router)


@app.get("/", tags=["Root"])
def read_root():
    """Root endpoint - API health check."""
    return {
        "message": "Task Planner API is running!",
        "version": settings.api_version,
        "docs": "/docs"
    }


@app.get("/health", tags=["Root"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app",
                host="0.0.0.0",
                port=8000,
                reload=True  # Auto-reload on code changes during development
                )
