# Task & Habit Tracker API (FastAPI)

Dự án Backend thực hành chuẩn quy trình đi làm với **Python + FastAPI + SQLite + Pytest + Ruff**.

## Cấu trúc dự án

```text
task-tracker-api/
├── app/
│   ├── config.py        # Cấu hình ứng dụng qua biến môi trường
│   ├── main.py          # Khởi tạo FastAPI app & health check
│   ├── repository.py    # Tầng truy vấn dữ liệu SQLite
│   ├── schemas.py       # Hợp đồng dữ liệu (Pydantic request/response)
│   └── routers/
│       └── tasks.py     # Các endpoint REST API (/api/v1/tasks)
└── tests/
    └── test_tasks.py    # Kiểm thử tự động CRUD & validation
```

## Lệnh thường dùng

```powershell
# Cài đặt thư viện
uv sync

# Chạy server dev (mở Swagger UI tại http://127.0.0.1:8000/docs)
uv run uvicorn app.main:app --reload

# Chạy toàn bộ test
uv run pytest -v

# Kiểm tra style & lỗi code (linter)
uv run ruff check .
```

## Lộ trình bài tập tự luyện tiếp theo

1. **Giai đoạn 1 — Nắm chắc CRUD & Filtering:**
   - Thêm lọc danh sách task theo `status` (`todo`, `in_progress`, `done`) và phân trang (`limit`, `offset`).
   - Thêm trường `due_date` và kiểm tra validation ngày hợp lệ.
2. **Giai đoạn 2 — Habits & Auth:**
   - Thêm bảng `users` + đăng ký/đăng nhập bằng JWT (`POST /api/v1/auth/register`, `/login`).
   - Gắn `owner_id` cho mỗi task để người dùng chỉ xem/sửa được task của chính mình.
3. **Giai đoạn 3 — Chuẩn Production:**
   - Chuyển sang SQLAlchemy + Alembic migrations (PostgreSQL hoặc SQLite).
   - Viết `Dockerfile` và `docker-compose.yml`.
