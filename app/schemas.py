from enum import StrEnum

from pydantic import BaseModel, Field


class TaskStatus(StrEnum):
    """Allowed workflow states for a task."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskCreate(BaseModel):
    """Request payload for creating a task or daily habit."""

    title: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    is_daily_habit: bool = False


class TaskUpdate(BaseModel):
    """Request payload for partially updating an existing task."""

    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    status: TaskStatus | None = None
    is_daily_habit: bool | None = None


class TaskResponse(BaseModel):
    """Serialized task representation returned by API endpoints."""

    id: int
    title: str
    description: str | None
    status: TaskStatus
    is_daily_habit: bool
    created_at: str
    updated_at: str


class TaskListResponse(BaseModel):
    """Paginated response wrapper for listing tasks."""

    items: list[TaskResponse]
    total: int
    limit: int
    offset: int
