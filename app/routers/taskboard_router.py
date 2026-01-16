from typing import List, Dict, Any
from fastapi import APIRouter, Depends, Query

from app.models import TaskBoardDTO
from app.services import TaskBoardService, TaskService

router = APIRouter(prefix="/boards", tags=["TaskBoards"])


def get_taskboard_service() -> TaskBoardService:
    return TaskBoardService()


def get_task_service() -> TaskService:
    return TaskService()


@router.post("/", status_code=201, response_model=Dict[str, str])
def create_taskboard(board: TaskBoardDTO, service: TaskBoardService = Depends(get_taskboard_service)) -> Dict[str, str]:
    board_id = service.create_board(board)
    return {"board_id": board_id, "status": "TaskBoard created successfully"}


@router.get("/", response_model=List[Dict[str, Any]])
def get_all_taskboards(project: str = Query(None, description="Filter by project name"),
                       service: TaskBoardService = Depends(get_taskboard_service)) -> List[Dict[str, Any]]:
    if project:
        return service.get_all_taskboards_by_project(project)
    return service.get_all_taskboards()


@router.get("/projects", response_model=List[str])
def get_all_projects(service: TaskBoardService = Depends(get_taskboard_service)) -> List[str]:
    return service.get_all_projects()


@router.get("/{board_id}", response_model=Dict[str, Any])
def get_taskboard(board_id: str, service: TaskBoardService = Depends(get_taskboard_service)) -> Dict[str, Any]:
    return service.get_board(board_id)


@router.get("/{board_id}/tasks", response_model=List[Dict[str, Any]])
def get_board_tasks(board_id: str, task_service: TaskService = Depends(get_task_service)) -> List[Dict[str, Any]]:
    return task_service.get_tasks_by_board(board_id)


@router.get("/{board_id}/statistics", response_model=Dict[str, Any])
def get_board_statistics(board_id: str, service: TaskBoardService = Depends(get_taskboard_service)) -> Dict[str, Any]:
    return service.get_taskboard_statistics(board_id)


@router.put("/{board_id}", response_model=Dict[str, Any])
def update_taskboard(board_id: str, updates: Dict[str, Any],
                     service: TaskBoardService = Depends(get_taskboard_service)) -> Dict[str, Any]:
    return service.update_taskboard(board_id, updates)


@router.post("/{board_id}/close", response_model=Dict[str, Any])
def close_taskboard(board_id: str, service: TaskBoardService = Depends(get_taskboard_service)) -> Dict[str, Any]:
    return service.close_taskboard(board_id)


@router.post("/{board_id}/reopen", response_model=Dict[str, Any])
def reopen_taskboard(board_id: str, service: TaskBoardService = Depends(get_taskboard_service)) -> Dict[str, Any]:
    return service.reopen_taskboard(board_id)


@router.delete("/{board_id}", status_code=204)
def delete_taskboard(board_id: str, service: TaskBoardService = Depends(get_taskboard_service)) -> None:
    service.delete_taskboard(board_id)