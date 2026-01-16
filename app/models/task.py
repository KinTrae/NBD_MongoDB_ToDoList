from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.enums import PriorityLevel

class TaskDTO(BaseModel):
    board_id: str
    title: str
    is_done: bool = False
    deadline: Optional[datetime] = None
    priority: PriorityLevel = PriorityLevel.MEDIUM
    dedicated_time: Optional[int] = None

    class Config:
        use_enum_values = True

class TaskDBModel(BaseModel):
    board_id: str
    title: str
    is_done: bool = False
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: PriorityLevel = PriorityLevel.MEDIUM
    dedicated_time: Optional[int] = None
    devoted_time : int = 0
    created_at: datetime = Field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None

    class Config:
        use_enum_values = True

