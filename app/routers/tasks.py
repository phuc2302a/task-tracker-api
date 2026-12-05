from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status

from app.repository import TaskRepository
from app.schemas import TaskCreate, TaskListResponse, TaskResponse, TaskStatus, TaskUpdate

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])


def get_repository(request: Request) -> TaskRepository:
    """Provide the application's TaskRepository from app state."""
    return request.app.state.repo


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    repo: TaskRepository = Depends(get_repository),
) -> TaskResponse:
    """Create a new task or daily habit."""
    return repo.create(payload)


@router.get("", response_model=TaskListResponse)
def list_tasks(
    task_status: TaskStatus | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    repo: TaskRepository = Depends(get_repository),
) -> TaskListResponse:
    """List tasks with optional status filtering and pagination."""
    items, total = repo.list_all(status=task_status, limit=limit, offset=offset)
    return TaskListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    repo: TaskRepository = Depends(get_repository),
) -> TaskResponse:
    """Get a single task by ID."""
    task = repo.get_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    repo: TaskRepository = Depends(get_repository),
) -> TaskResponse:
    """Partially update an existing task."""
    task = repo.update(task_id, payload)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    repo: TaskRepository = Depends(get_repository),
) -> Response:
    """Delete a task by ID."""
    deleted = repo.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
