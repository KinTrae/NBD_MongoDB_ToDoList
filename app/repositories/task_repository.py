from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import PyMongoError
from pymongo.results import InsertOneResult, UpdateResult, DeleteResult

from app.models import TaskDBModel
from app.db import task_collection
from datetime import datetime
from typing import Optional, Dict, Any, List


class TaskRepository:

    def create(self, task: TaskDBModel) -> str:
        result: InsertOneResult = task_collection.insert_one(task.model_dump())
        return str(result.inserted_id)

    def find_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        try:
            task = task_collection.find_one({"_id": ObjectId(task_id)})

            if task:
                task["_id"] = str(task["_id"])
            return task
        except (InvalidId, PyMongoError):
            return None

    def find_all(self) -> List[Dict[str, Any]]:
        pipeline = [{"$addFields": {"has_deadline": {"$cond": [{"$ifNull": ["$deadline", False]}, 1, 0]}}},
                    {"$sort": {"is_done": 1, "has_deadline": -1, "deadline": 1, "priority": -1}}]

        tasks = list(task_collection.aggregate(pipeline))

        for task in tasks:
            task["_id"] = str(task["_id"])
        return tasks

    def find_by_board_id(self, board_id: str) -> List[Dict[str, Any]]:
        pipeline = [{"$match": {"board_id": board_id}},
                    {"$addFields": {"has_deadline": {"$cond": [{"$ifNull": ["$deadline", False]}, 1, 0]}}},
                    {"$sort": {"is_done": 1, "has_deadline": -1, "deadline": 1, "priority": -1}}]

        tasks = list(task_collection.aggregate(pipeline))

        for task in tasks:
            task["_id"] = str(task["_id"])

        return tasks

    def has_open_tasks(self, board_id: str) -> bool:
        count = task_collection.count_documents(
            {"board_id": board_id, "is_done": False}
        )
        return count > 0

    def update(self, task_id: str, updates: Dict[str, Any]) -> bool:
        try:
            result: UpdateResult = task_collection.update_one(
                {"_id": ObjectId(task_id)},
                {"$set": updates}
            )
            return result.modified_count > 0
        except (InvalidId, PyMongoError):
            return False

    def update_status(self, task_id: str, is_done: bool) -> bool:
        updates: Dict[str, Any] = {"is_done": is_done}

        if is_done:
            updates["ended_at"] = datetime.now()

        return self.update(task_id, updates)

    def delete(self, task_id: str) -> bool:
        try:
            result: DeleteResult = task_collection.delete_one({"_id": ObjectId(task_id)})
            return result.deleted_count > 0
        except (InvalidId, PyMongoError):
            return False

    def get_board_statistics(self, board_id: str) -> Dict[str, Any]:
        now = datetime.now()

        pipeline = [
            {"$match": {"board_id": board_id}},
            {
                "$facet": {
                    # Count total tasks
                    "total": [
                        {"$count": "count"}
                    ],
                    # Count done tasks
                    "done": [
                        {"$match": {"is_done": True}},
                        {"$count": "count"}
                    ],
                    # Count overdue tasks
                    "overdue": [
                        {"$match": {
                            "deadline": {"$lt": now},
                            "is_done": False
                        }},
                        {"$count": "count"}
                    ],
                    # Find most overdue task
                    "most_overdue": [
                        {"$match": {
                            "deadline": {"$lt": now},
                            "is_done": False
                        }},
                        {"$sort": {"deadline": 1}},
                        {"$limit": 1},
                        {"$project": {
                            "_id": {"$toString": "$_id"},
                            "title": 1,
                            "deadline": 1,
                            "days_overdue": {
                                "$dateDiff": {
                                    "startDate": "$deadline",
                                    "endDate": now,
                                    "unit": "day"
                                }
                            }
                        }}
                    ],
                    # Time statistics
                    "time_stats": [
                        {
                            "$group": {
                                "_id": None,
                                "total_dedicated": {"$sum": {"$ifNull": ["$dedicated_time", 0]}},
                                "total_devoted": {"$sum": {"$ifNull": ["$devoted_time", 0]}}
                            }
                        }
                    ]
                }
            }
        ]

        result = list(task_collection.aggregate(pipeline))

        if not result:
            return {
                "total_tasks": 0,
                "done_tasks": 0,
                "to_do_tasks": 0,
                "overdue_tasks_count": 0,
                "days_overdue": 0,
                "most_overdue_task": None,
                "total_dedicated_time_minutes": 0,
                "total_devoted_time_minutes": 0
            }

        data = result[0]

        total_tasks = data["total"][0]["count"] if data["total"] else 0
        done_tasks = data["done"][0]["count"] if data["done"] else 0
        overdue_count = data["overdue"][0]["count"] if data["overdue"] else 0

        most_overdue = None
        days_overdue = 0
        if data["most_overdue"]:
            most_overdue = data["most_overdue"][0]
            days_overdue = most_overdue.get("days_overdue", 0)

        time_stats = data["time_stats"][0] if data["time_stats"] else {}

        return {
            "total_tasks": total_tasks,
            "done_tasks": done_tasks,
            "to_do_tasks": total_tasks - done_tasks,
            "overdue_tasks_count": overdue_count,
            "days_overdue": days_overdue,
            "most_overdue_task": most_overdue,
            "total_dedicated_time_minutes": time_stats.get("total_dedicated", 0),
            "total_devoted_time_minutes": time_stats.get("total_devoted", 0)
        }
