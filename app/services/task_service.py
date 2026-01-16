from typing import List, Dict, Any
from fastapi import HTTPException

from app.models import TaskDTO, TaskDBModel
from app.repositories import TaskRepository, TaskBoardRepository


class TaskService:

    def __init__(self):
        self.task_repository = TaskRepository()
        self.taskboard_repository = TaskBoardRepository()

    def create_task(self, task_dto: TaskDTO) -> str:
        taskboard = self.taskboard_repository.find_by_id(task_dto.board_id)
        if not taskboard:
            raise HTTPException(
                status_code=404,
                detail=f"TaskBoard with id {task_dto.board_id} not found"
            )

        # create task
        task_db_model = TaskDBModel(**task_dto.model_dump())
        task_id = self.task_repository.create(task_db_model)

        # add task to taskboard
        self.taskboard_repository.add_task(task_dto.board_id, task_id)

        # reopen taskboard if it was closed
        if taskboard.get("is_done"):
            self.taskboard_repository.update_status(task_dto.board_id, False)

        return task_id

    def get_task(self, task_id: str) -> Dict[str, Any]:
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=404,
                detail=f"Task with id {task_id} not found"
            )
        return task

    def get_all_tasks(self) -> List[Dict[str, Any]]:
        return self.task_repository.find_all()

    def get_tasks_by_board(self, board_id: str) -> List[Dict[str, Any]]:
        return self.task_repository.find_by_board_id(board_id)

    def update_task(self, task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=404,
                detail=f"Task with id {task_id} not found"
            )

        success = self.task_repository.update(task_id, updates)
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to update task"
            )
        return self.task_repository.find_by_id(task_id)

    def reopen_task(self, task_id: str) -> Dict[str, Any]:
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=404,
                detail=f"Task with id {task_id} not found"
            )

        # Reopen task
        self.task_repository.update_status(task_id, False)

        # Reopen parent board if needed
        board = self.taskboard_repository.find_by_id(task["board_id"])
        if board and board.get("is_done"):
            self.taskboard_repository.update_status(task["board_id"], False)

        return self.task_repository.find_by_id(task_id)

    def close_task(self, task_id: str) -> Dict[str, Any]:
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=404,
                detail=f"Task with task id {task_id} not found"
            )

        self.task_repository.update_status(task_id, True)
        return self.task_repository.find_by_id(task_id)

    def delete_task(self, task_id: str):
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=404,
                detail=f"Task with id {task_id} not found"
            )

        # remove task from taskboard
        self.taskboard_repository.remove_task(task["board_id"], task_id)

        # delete task
        self.task_repository.delete(task_id)