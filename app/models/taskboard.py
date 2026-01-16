from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

from app.models.enums import PriorityLevel
from app.models.constants import DEFAULT_PROJECT


class TaskBoardDTO(BaseModel):
    name: str
    project: str = DEFAULT_PROJECT
    is_done: bool = False
    deadline: Optional[datetime] = None
    priority: PriorityLevel = PriorityLevel.MEDIUM

    class Config:
        use_enum_values = True

class TaskBoardDBModel(TaskBoardDTO):
    name: str
    project: str = DEFAULT_PROJECT
    is_done: bool = False
    deadline: Optional[datetime] = None
    priority: PriorityLevel = PriorityLevel.MEDIUM
    tasks: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None

    class Config:
        use_enum_values = True