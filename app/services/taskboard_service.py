from fastapi import HTTPException
from typing import List, Dict, Any

from app.models import TaskBoardDTO, TaskBoardDBModel
from app.repositories import TaskRepository, TaskBoardRepository


class TaskBoardService:

    def __init__(self):
        self.task_repository = TaskRepository()
        self.taskboard_repository = TaskBoardRepository()

    def create_board(self, board_dto: TaskBoardDTO) -> str:
        taskboard_db_model = TaskBoardDBModel(**board_dto.model_dump())
        taskboard_id = self.taskboard_repository.create(taskboard_db_model)
        return taskboard_id

    def get_board(self, board_id: str) -> Dict[str, Any]:
        taskboard = self.taskboard_repository.find_by_id(board_id)
        if not taskboard:
            raise HTTPException(
                status_code=404,
                detail=f"TaskBoard with id {board_id} not found"
            )
        return taskboard

    def get_all_taskboards(self) -> List[Dict[str, Any]]:
        return self.taskboard_repository.find_all()

    def get_all_taskboards_by_project(self, project_name: str) -> List[Dict[str, Any]]:
        return self.taskboard_repository.find_by_project(project_name)

    def get_all_projects(self) -> List[str]:
        return self.taskboard_repository.get_all_projects()

    def update_taskboard(self, board_id, updates: dict):
        taskboard = self.taskboard_repository.find_by_id(board_id)
        if not taskboard:
            raise HTTPException(
                status_code=404,
                detail=f"TaskBoard with id {board_id} not found"
            )

        success = self.taskboard_repository.update(board_id, updates)
        if not success:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to update TaskBoard with id {board_id}"
            )
        return self.taskboard_repository.find_by_id(board_id)

    def close_taskboard(self, board_id: str):
        taskboard = self.taskboard_repository.find_by_id(board_id)
        if not taskboard:
            raise HTTPException(
                status_code=404,
                detail=f"TaskBoard with id {board_id} not found"
            )

        # Check if all tasks are completed
        if self.task_repository.has_open_tasks(board_id):
                raise HTTPException(
                    status_code=400,
                    detail="Cannot close TaskBoard: some tasks are not completed"
                )

        self.taskboard_repository.update_status(board_id, True)
        return self.taskboard_repository.find_by_id(board_id)

    def reopen_taskboard(self, board_id: str) -> Dict[str, Any]:
        taskboard = self.taskboard_repository.find_by_id(board_id)
        if not taskboard:
            raise HTTPException(
                status_code=404,
                detail=f"TaskBoard with id {board_id} not found"
            )

        self.taskboard_repository.update_status(board_id, False)
        return self.taskboard_repository.find_by_id(board_id)

    def delete_taskboard(self, board_id) -> None:
        taskboard = self.taskboard_repository.find_by_id(board_id)
        if not taskboard:
            raise HTTPException(
                status_code=404,
                detail=f"TaskBoard with id {board_id} not found"
            )

        # Delete all tasks associated with the taskboard
        tasks = self.task_repository.find_by_board_id(board_id)
        for task in tasks:
            self.task_repository.delete(task["_id"])

        # Delete the taskboard itself
        self.taskboard_repository.delete(board_id)

    def get_taskboard_statistics(self, board_id: str) -> Dict[str, Any]:
        board = self.taskboard_repository.find_by_id(board_id)
        if not board:
            raise HTTPException(
                status_code=404,
                detail=f"TaskBoard with id {board_id} not found"
            )

        # Get statistics from repository (MongoDB aggregation)
        stats = self.task_repository.get_board_statistics(board_id)

        # Calculate progress percentage
        progress = 0
        if stats["total_tasks"] > 0:
            progress = (stats["done_tasks"] / stats["total_tasks"]) * 100

        # Combine with board info
        return {
            "board_id": board_id,
            "board_name": board["name"],
            "project": board["project"],
            "total_tasks": stats["total_tasks"],
            "done_tasks": stats["done_tasks"],
            "to_do_tasks": stats["to_do_tasks"],
            "progress": round(progress, 2),
            "overdue_tasks_count": stats["overdue_tasks_count"],
            "days_overdue": stats["days_overdue"],
            "most_overdue_task": stats["most_overdue_task"],
            "total_dedicated_time_minutes": stats["total_dedicated_time_minutes"],
            "total_devoted_time_minutes": stats["total_devoted_time_minutes"],
            "is_done": board.get("is_done", False)
        }
