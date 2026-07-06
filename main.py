from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from datetime import datetime, timezone

from models import TaskCreateSchema, TaskStatusUpdateSchema

app = FastAPI(
    title="Team Task Management API",
    version="1.0.0"
)

# In-memory Database

tasks_db = [
    {
        "id": 1,
        "title": "Thiet ke database Shop AI",
        "description": "Xay dung bang va toi uu index",
        "assignee": "QuyDev",
        "priority": 1,
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2,
        "title": "Code bo API Authen",
        "description": "Trien khai filter verify JWT token",
        "assignee": "FixerQ",
        "priority": 2,
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]
    
# HÀM LẤY THỜI GIAN
def get_timestamp():
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )

# HÀM TẠO UNIFIED RESPONSE
def build_response(
    request: Request,
    status_code: int,
    message: str,
    data=None,
    error=None
):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": get_timestamp(),
            "path": request.url.path
        }
    )

# HÀM TÍNH ANALYTICS
def calculate_team_metrics():

    total_tasks = len(tasks_db)

    completed_tasks = sum(
        1
        for task in tasks_db
        if task["status"] == "done"
    )

    if total_tasks == 0:
        completion_rate = 0
    else:
        completion_rate = round(
            completed_tasks / total_tasks * 100,
            2
        )

    return (
        total_tasks,
        completed_tasks,
        completion_rate
    )

# ============================================
@app.get("/tasks")
def get_all_tasks(
    request: Request,
    status: str | None = None
):
    """
    Lấy danh sách công việc.
    Có hỗ trợ lọc theo trạng thái.
    """

    if status is None:
        result = tasks_db
    else:
        result = [
            task
            for task in tasks_db
            if task["status"] == status
        ]

    return build_response(
        request=request,
        status_code=200,
        message="Lấy danh sách công việc thành công!",
        data=result,
        error=None
    )

# =========================================================
@app.post("/tasks")
def create_task(
    task_in: TaskCreateSchema,
    request: Request
):
    """
    Tạo mới công việc.
    """

    # Kiểm tra trùng tiêu đề
    for task in tasks_db:

        if task["title"] == task_in.title:

            raise HTTPException(
                status_code=400,
                detail="ERR-TASK-01: Task conflict: Title field duplicates an existing record."
            )

    # Sinh ID mới
    if tasks_db:
        new_id = max(task["id"] for task in tasks_db) + 1
    else:
        new_id = 1

    # Tạo dữ liệu mới
    new_task = {
        "id": new_id,
        "title": task_in.title,
        "description": task_in.description,
        "assignee": task_in.assignee,
        "priority": task_in.priority,
        "status": "todo",
        "created_at": get_timestamp()
    }

    # Thêm vào database
    tasks_db.append(new_task)

    return build_response(
        request=request,
        status_code=201,
        message="Khởi tạo công việc mới thành công!",
        data=new_task,
        error=None
    )

# ===================================================
@app.put("/tasks/{task_id}")
def update_task_status(
    task_id: int,
    status_in: TaskStatusUpdateSchema,
    request: Request
):
    """
    Cập nhật trạng thái công việc.
    """

    # Tìm công việc theo ID
    task = next(
        (
            task
            for task in tasks_db
            if task["id"] == task_id
        ),
        None
    )

    # Không tìm thấy
    if task is None:

        raise HTTPException(
            status_code=404,
            detail="ERR-TASK-03: Task not found."
        )

    # Đã hoàn thành thì không cho cập nhật
    if task["status"] == "done":

        raise HTTPException(
            status_code=400,
            detail="ERR-TASK-04: Completed task cannot be updated."
        )

    # Cập nhật trạng thái
    task["status"] = status_in.status

    return build_response(
        request=request,
        status_code=200,
        message="Cập nhật tiến độ công việc thành công!",
        data=task,
        error=None
    )

# ============================================================
@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics(
    request: Request
):
    """
    Thống kê hiệu suất nhóm.
    """

    (
        total_tasks,
        completed_tasks,
        completion_rate
    ) = calculate_team_metrics()

    analytics = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate_percentage": completion_rate
    }

    return build_response(
        request=request,
        status_code=200,
        message="Lấy số liệu thống kê hiệu suất nhóm thành công!",
        data=analytics,
        error=None
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "message": "Lỗi: Dữ liệu đầu vào không hợp lệ hoặc sai định dạng quy định!",
            "data": None,
            "error": "ERR-VAL-422: Validation error at Request Body fields constraint layout.",
            "timestamp": get_timestamp(),
            "path": request.url.path
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):

    if exc.status_code == 400:

        if "ERR-TASK-01" in str(exc.detail):

            message = "Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!"

        elif "ERR-TASK-04" in str(exc.detail):

            message = "Lỗi: Công việc đã hoàn thành, không thể cập nhật lại trạng thái!"

        else:

            message = "Yêu cầu không hợp lệ!"

    elif exc.status_code == 404:

        message = "Lỗi: Không tìm thấy công việc yêu cầu!"

    else:

        message = "Đã xảy ra lỗi."

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": message,
            "data": None,
            "error": exc.detail,
            "timestamp": get_timestamp(),
            "path": request.url.path
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "statusCode": 500,
            "message": "Lỗi hệ thống! Vui lòng thử lại sau.",
            "data": None,
            "error": f"ERR-SYS-500: {type(exc).__name__}",
            "timestamp": get_timestamp(),
            "path": request.url.path
        }
    )

