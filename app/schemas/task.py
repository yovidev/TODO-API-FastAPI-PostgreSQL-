from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional, Literal
from datetime import datetime

StatusLiteral = Literal["pending", "completed"]

class TaskBase(BaseModel):
    title: str = Field(max_length=200)
    description: Optional[str] = None
    status: Optional[StatusLiteral] = None

class TaskCreate(TaskBase):
    title: str

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = None
    status: Optional[StatusLiteral] = None

class TaskOut(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    status: StatusLiteral
    created_at: datetime
    user_id: UUID
