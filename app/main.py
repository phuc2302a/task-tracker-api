from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.repository import TaskRepository
from app.routers import tasks


def create_app(db_path: str | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()
    resolved_db_path = db_path or settings.db_path
    repo = TaskRepository(resolved_db_path)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        repo.init_db()
        application.state.repo = repo
        yield

    application = FastAPI(title=settings.app_name, lifespan=lifespan)
    application.include_router(tasks.router)

    @application.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        """Return service health status."""
        return {"status": "ok"}

    return application


app = create_app()
