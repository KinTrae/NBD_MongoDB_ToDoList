from fastapi import APIRouter, Depends
from typing import Dict, Any, List

from app.models import TaskDTO
from app.services import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_service():
    return TaskService()


@router.post("/", status_code=201, response_model=Dict[str, Any])
def create_task(task: TaskDTO, service: TaskService = Depends(get_task_service)) -> Dict[str, Any]:
    task_id = service.create_task(task)
    return {"task_id": task_id, "status": "Task created succesfully"}


@router.get("/{task_id}", response_model=Dict[str, Any])
def get_task(task_id: str, service: TaskService = Depends(get_task_service)) -> Dict[str, Any]:
    return service.get_task(task_id)


@router.get("/", response_model=List[Dict[str, Any]])
def get_all_tasks(service: TaskService = Depends(get_task_service)) -> List[Dict[str, Any]]:
    return service.get_all_tasks()


@router.put("/{task_id}", response_model=Dict[str, Any])
def update_task(task_id: str, updates: Dict[str, Any], service: TaskService = Depends(get_task_service)) -> Dict[
    str, Any]:
    return service.update_task(task_id, updates)


@router.post("/{task_id}/close", response_model=Dict[str, Any])
def close_task(task_id: str, service: TaskService = Depends(get_task_service)) -> Dict[str, Any]:
    return service.close_task(task_id)


@router.post("/{task_id}/reopen", response_model=Dict[str, Any])
def reopen_task(task_id: str, service: TaskService = Depends(get_task_service)) -> Dict[str, Any]:
    return service.reopen_task(task_id)


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: str, service: TaskService = Depends(get_task_service)) -> None:
    service.delete_task(task_id)
