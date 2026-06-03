from pydantic import BaseModel


class TaskCreateRequest(BaseModel):
    goal: str
    target: str


class TaskCreateResponse(BaseModel):
    task_id: int


class TaskStatusResponse(BaseModel):
    task_id: int
    goal: str
    target: str
    status: str
    findings: list[dict]
