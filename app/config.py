from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # MongoDB settings
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "task_planner"

    # Collections
    # tasks_collection: str = "tasks_demo"
    tasks_collection: str = "tasks"
    taskboards_collection: str = "taskboards"
    # taskboards_collection: str = "taskboards_demo"

    # API settings
    api_title : str = "Task Planner API"
    api_version: str = "1.0"
    description: str = "API for managing task boards and tasks."

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()