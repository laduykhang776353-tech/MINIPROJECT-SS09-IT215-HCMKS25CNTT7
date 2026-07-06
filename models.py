from pydantic import BaseModel, Field, ConfigDict


class TaskCreateSchema(BaseModel):
    title: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Tiêu đề công việc"
    )

    description: str = Field(
        ...,
        min_length=1,
        description="Mô tả công việc"
    )

    assignee: str = Field(
        ...,
        min_length=1,
        description="Người thực hiện"
    )

    priority: int = Field(
        ...,
        ge=1,
        le=5,
        description="Độ ưu tiên từ 1 đến 5"
    )

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class TaskStatusUpdateSchema(BaseModel):
    status: str = Field(
        ...,
        pattern="^(todo|in_progress|done)$"
    )


class ApiResponse(BaseModel):
    statusCode: int
    message: str
    data: object | list | None
    error: str | None
    timestamp: str
    path: str