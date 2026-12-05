import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime

from app.schemas import TaskCreate, TaskResponse, TaskStatus, TaskUpdate


def _utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(UTC).isoformat()


def _row_to_task(row: sqlite3.Row) -> TaskResponse:
    """Map a SQLite row to a TaskResponse model."""
    return TaskResponse(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        status=TaskStatus(row["status"]),
        is_daily_habit=bool(row["is_daily_habit"]),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


class TaskRepository:
    """SQLite-backed persistence layer for tasks and daily habits."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def init_db(self) -> None:
        """Create the tasks table if it does not already exist."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    status TEXT NOT NULL,
                    is_daily_habit INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def create(self, payload: TaskCreate) -> TaskResponse:
        """Insert a new task and return the stored record."""
        now = _utc_now_iso()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO tasks (
                    title, description, status, is_daily_habit, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.title.strip(),
                    payload.description,
                    TaskStatus.TODO.value,
                    int(payload.is_daily_habit),
                    now,
                    now,
                ),
            )
            task_id = cursor.lastrowid
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_task(row)

    def list_all(
        self,
        status: TaskStatus | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[TaskResponse], int]:
        """Return a page of tasks and the total matching count."""
        where_clause = " WHERE status = ?" if status is not None else ""
        filter_params: tuple[object, ...] = (status.value,) if status is not None else ()
        with self._connect() as conn:
            total_row = conn.execute(
                f"SELECT COUNT(*) FROM tasks{where_clause}",
                filter_params,
            ).fetchone()
            total = int(total_row[0]) if total_row is not None else 0
            rows = conn.execute(
                f"SELECT * FROM tasks{where_clause} ORDER BY id DESC LIMIT ? OFFSET ?",
                (*filter_params, limit, offset),
            ).fetchall()
        return [_row_to_task(row) for row in rows], total

    def get_by_id(self, task_id: int) -> TaskResponse | None:
        """Fetch a single task by ID, or None if missing."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_task(row) if row is not None else None

    def update(self, task_id: int, payload: TaskUpdate) -> TaskResponse | None:
        """Apply partial updates to an existing task."""
        existing = self.get_by_id(task_id)
        if existing is None:
            return None

        updates = payload.model_dump(exclude_unset=True)
        new_title = updates.get("title", existing.title)
        if isinstance(new_title, str):
            new_title = new_title.strip()
        new_description = updates.get("description", existing.description)
        new_status = updates.get("status", existing.status)
        if isinstance(new_status, TaskStatus):
            new_status_val = new_status.value
        else:
            new_status_val = str(new_status)
        new_habit = updates.get("is_daily_habit", existing.is_daily_habit)
        now = _utc_now_iso()

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, status = ?, is_daily_habit = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    new_title,
                    new_description,
                    new_status_val,
                    int(bool(new_habit)),
                    now,
                    task_id,
                ),
            )
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_task(row)

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID; return True if a row was deleted."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0
