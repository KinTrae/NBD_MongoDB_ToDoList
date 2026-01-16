from typing import Dict, Any, List, Optional
from bson import ObjectId
from pymongo.results import InsertOneResult, UpdateResult, DeleteResult
from app.models import TaskBoardDBModel
from app.db import taskboard_collection
from datetime import datetime


class TaskBoardRepository:

    def create(self, taskboard: TaskBoardDBModel) -> str:
        result: InsertOneResult = taskboard_collection.insert_one(taskboard.model_dump())
        return str(result.inserted_id)

    def find_by_id(self, board_id: str) -> Optional[Dict[str, Any]]:
        try:
            taskboard = taskboard_collection.find_one(
                {"_id": ObjectId(board_id)}
            )
            if taskboard:
                taskboard["_id"] = str(taskboard["_id"])

            return taskboard
        except Exception:
            return None

    def find_by_project(self, project_name: str) -> List[Dict[str, Any]]:
        taskboards = list(taskboard_collection.find(
            {"project": project_name}
        ))

        for taskboard in taskboards:
            taskboard["_id"] = str(taskboard["_id"])

        return taskboards

    def find_all(self) -> List[Dict[str, Any]]:
        taskboards = list(taskboard_collection.find())

        for taskboard in taskboards:
            taskboard["_id"] = str(taskboard["_id"])

        return taskboards

    def update(self, board_id: str, updates: Dict[str, Any]) -> bool:
        try:
            result: UpdateResult = taskboard_collection.update_one(
                {"_id": ObjectId(board_id)},
                {"$set": updates}
            )
            return result.modified_count > 0
        except Exception:
            return False

    def update_status(self, board_id: str, is_done: bool) -> bool:
        updates = {"is_done": is_done}

        if is_done:
            updates["ended_at"] = datetime.now()

        return self.update(board_id, updates)

    def delete(self, board_id: str) -> bool:
        try:
            result: DeleteResult = taskboard_collection.delete_one({"_id": ObjectId(board_id)})
            return result.deleted_count > 0
        except Exception:
            return False

    def get_all_projects(self) -> List[str]:
        projects = taskboard_collection.distinct("project")
        return sorted(projects)

    def add_task(self, board_id: str, task_id: str) -> bool:
        try:
            result: UpdateResult = taskboard_collection.update_one(
                {"_id": ObjectId(board_id)},
                {
                    "$push": {"tasks": task_id}}
            )
            return result.modified_count > 0
        except Exception:
            return False

    def remove_task(self, board_id: str, task_id: str) -> bool:
        try:
            result: UpdateResult = taskboard_collection.update_one(
                {"_id": ObjectId(board_id)},
                {"$pull": {"tasks": task_id}}
            )
            return result.modified_count > 0
        except Exception:
            return False


