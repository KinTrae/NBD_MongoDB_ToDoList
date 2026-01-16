"""
Database seeding script.

This script populates the database with demo data for testing and demonstration.
"""

from datetime import datetime, timedelta
from app.db import task_collection, taskboard_collection, init_db
from app.models import TaskDBModel, PriorityLevel, TaskBoardDBModel

def clear_database():
    task_collection.delete_many({})
    taskboard_collection.delete_many({})
    print("🗑️  Database cleared")


def seed_taskboards():
    print("📋 Creating taskboards...")

    boards = []

    # Board 1: Backend Development (in progress)
    board1 = TaskBoardDBModel(
        name="Backend API Development",
        project="University Project",
        is_done=False,
        deadline=datetime.now() + timedelta(days=7),
        priority=PriorityLevel.HIGH,
        tasks=[],
        created_at=datetime.now() - timedelta(days=10)
    )

    # Board 2: Frontend Development (in progress)
    board2 = TaskBoardDBModel(
        name="Frontend Interface",
        project="University Project",
        is_done=False,
        deadline=datetime.now() + timedelta(days=10),
        priority=PriorityLevel.HIGH,
        tasks=[],
        created_at=datetime.now() - timedelta(days=8)
    )

    # Board 3: Documentation (completed)
    board3 = TaskBoardDBModel(
        name="Project Documentation",
        project="University Project",
        is_done=True,
        deadline=datetime.now() - timedelta(days=2),
        priority=PriorityLevel.MEDIUM,
        tasks=[],
        created_at=datetime.now() - timedelta(days=15),
        ended_at=datetime.now() - timedelta(days=1)
    )

    # Board 4: Personal Tasks
    board4 = TaskBoardDBModel(
        name="Personal TODO",
        project="INNE",
        is_done=False,
        deadline=None,
        priority=PriorityLevel.LOW,
        tasks=[],
        created_at=datetime.now() - timedelta(days=5)
    )

    # Board 5: Overdue project
    board5 = TaskBoardDBModel(
        name="Database Optimization",
        project="Side Project",
        is_done=False,
        deadline=datetime.now() - timedelta(days=5),  # Overdue!
        priority=PriorityLevel.HIGH,
        tasks=[],
        created_at=datetime.now() - timedelta(days=20)
    )

    boards = [board1, board2, board3, board4, board5]

    for board in boards:
        result = taskboard_collection.insert_one(board.model_dump())
        board_id = str(result.inserted_id)
        print(f"  ✅ Created board: {board.name} (ID: {board_id})")

    return boards


def seed_tasks():
    print("📝 Creating tasks...")

    # Get all boards
    boards = list(taskboard_collection.find())

    if len(boards) < 5:
        print("⚠️  Not enough boards found!")
        return

    tasks_data = []

    # Tasks for Board 1 (Backend API) - mix of done and todo
    board1_id = str(boards[0]["_id"])
    tasks_data.extend([
        TaskDBModel(
            board_id=board1_id,
            title="Setup FastAPI project structure",
            is_done=True,
            priority=PriorityLevel.HIGH,
            dedicated_time=60,
            devoted_time=75,
            created_at=datetime.now() - timedelta(days=9),
            ended_at=datetime.now() - timedelta(days=8),
            deadline=datetime.now() - timedelta(days=7)
        ),
        TaskDBModel(
            board_id=board1_id,
            title="Implement Task models and DTOs",
            is_done=True,
            priority=PriorityLevel.HIGH,
            dedicated_time=90,
            devoted_time=120,
            created_at=datetime.now() - timedelta(days=8),
            ended_at=datetime.now() - timedelta(days=6),
            deadline=datetime.now() - timedelta(days=5)
        ),
        TaskDBModel(
            board_id=board1_id,
            title="Create repository layer",
            is_done=False,
            priority=PriorityLevel.HIGH,
            dedicated_time=120,
            devoted_time=60,
            created_at=datetime.now() - timedelta(days=6),
            deadline=datetime.now() + timedelta(days=2)
        ),
        TaskDBModel(
            board_id=board1_id,
            title="Add API endpoints",
            is_done=False,
            priority=PriorityLevel.MEDIUM,
            dedicated_time=150,
            devoted_time=0,
            created_at=datetime.now() - timedelta(days=4),
            deadline=datetime.now() + timedelta(days=4)
        ),
        TaskDBModel(
            board_id=board1_id,
            title="Write unit tests",
            is_done=False,
            priority=PriorityLevel.MEDIUM,
            dedicated_time=180,
            devoted_time=0,
            created_at=datetime.now() - timedelta(days=2),
            deadline=datetime.now() + timedelta(days=6)
        ),
    ])

    # Tasks for Board 2 (Frontend) - mostly todo
    board2_id = str(boards[1]["_id"])
    tasks_data.extend([
        TaskDBModel(
            board_id=board2_id,
            title="Design UI mockups",
            is_done=True,
            priority=PriorityLevel.HIGH,
            dedicated_time=120,
            devoted_time=140,
            created_at=datetime.now() - timedelta(days=7),
            ended_at=datetime.now() - timedelta(days=5),
            deadline=datetime.now() - timedelta(days=4)
        ),
        TaskDBModel(
            board_id=board2_id,
            title="Setup HTML structure",
            is_done=False,
            priority=PriorityLevel.HIGH,
            dedicated_time=60,
            devoted_time=30,
            created_at=datetime.now() - timedelta(days=5),
            deadline=datetime.now() + timedelta(days=3)
        ),
        TaskDBModel(
            board_id=board2_id,
            title="Style with CSS",
            is_done=False,
            priority=PriorityLevel.MEDIUM,
            dedicated_time=90,
            devoted_time=0,
            created_at=datetime.now() - timedelta(days=4),
            deadline=datetime.now() + timedelta(days=5)
        ),
        TaskDBModel(
            board_id=board2_id,
            title="Implement JavaScript logic",
            is_done=False,
            priority=PriorityLevel.HIGH,
            dedicated_time=180,
            devoted_time=0,
            created_at=datetime.now() - timedelta(days=3),
            deadline=datetime.now() + timedelta(days=7)
        ),
    ])

    # Tasks for Board 3 (Documentation) - all done
    board3_id = str(boards[2]["_id"])
    tasks_data.extend([
        TaskDBModel(
            board_id=board3_id,
            title="Write README",
            is_done=True,
            priority=PriorityLevel.MEDIUM,
            dedicated_time=30,
            devoted_time=45,
            created_at=datetime.now() - timedelta(days=14),
            ended_at=datetime.now() - timedelta(days=12),
            deadline=datetime.now() - timedelta(days=10)
        ),
        TaskDBModel(
            board_id=board3_id,
            title="Document API endpoints",
            is_done=True,
            priority=PriorityLevel.HIGH,
            dedicated_time=90,
            devoted_time=85,
            created_at=datetime.now() - timedelta(days=12),
            ended_at=datetime.now() - timedelta(days=8),
            deadline=datetime.now() - timedelta(days=7)
        ),
        TaskDBModel(
            board_id=board3_id,
            title="Create architecture diagrams",
            is_done=True,
            priority=PriorityLevel.LOW,
            dedicated_time=60,
            devoted_time=70,
            created_at=datetime.now() - timedelta(days=8),
            ended_at=datetime.now() - timedelta(days=1),
            deadline=datetime.now() - timedelta(days=2)
        ),
    ])

    # Tasks for Board 4 (Personal) - casual tasks
    board4_id = str(boards[3]["_id"])
    tasks_data.extend([
        TaskDBModel(
            board_id=board4_id,
            title="Buy groceries",
            is_done=False,
            priority=PriorityLevel.LOW,
            dedicated_time=30,
            devoted_time=0,
            created_at=datetime.now() - timedelta(days=3),
            deadline=datetime.now() + timedelta(days=1)
        ),
        TaskDBModel(
            board_id=board4_id,
            title="Call dentist",
            is_done=True,
            priority=PriorityLevel.MEDIUM,
            dedicated_time=15,
            devoted_time=10,
            created_at=datetime.now() - timedelta(days=4),
            ended_at=datetime.now() - timedelta(days=3),
            deadline=datetime.now() - timedelta(days=2)
        ),
    ])

    # Tasks for Board 5 (Overdue project) - some overdue
    board5_id = str(boards[4]["_id"])
    tasks_data.extend([
        TaskDBModel(
            board_id=board5_id,
            title="Analyze slow queries",
            is_done=True,
            priority=PriorityLevel.HIGH,
            dedicated_time=120,
            devoted_time=150,
            created_at=datetime.now() - timedelta(days=18),
            ended_at=datetime.now() - timedelta(days=15),
            deadline=datetime.now() - timedelta(days=14)
        ),
        TaskDBModel(
            board_id=board5_id,
            title="Create database indexes",
            is_done=False,
            priority=PriorityLevel.HIGH,
            dedicated_time=90,
            devoted_time=30,
            created_at=datetime.now() - timedelta(days=15),
            deadline=datetime.now() - timedelta(days=10)  # OVERDUE by 10 days!
        ),
        TaskDBModel(
            board_id=board5_id,
            title="Optimize aggregation pipelines",
            is_done=False,
            priority=PriorityLevel.MEDIUM,
            dedicated_time=180,
            devoted_time=0,
            created_at=datetime.now() - timedelta(days=12),
            deadline=datetime.now() - timedelta(days=3)  # OVERDUE by 3 days!
        ),
    ])

    # Insert all tasks and update board references
    for task in tasks_data:
        result = task_collection.insert_one(task.model_dump())
        task_id = str(result.inserted_id)

        # Add task ID to board's task list
        taskboard_collection.update_one(
            {"_id": boards[0]["_id"] if task.board_id == board1_id else
            boards[1]["_id"] if task.board_id == board2_id else
            boards[2]["_id"] if task.board_id == board3_id else
            boards[3]["_id"] if task.board_id == board4_id else
            boards[4]["_id"]},
            {"$push": {"tasks": task_id}}
        )

        print(f"  ✅ Created task: {task.title} (Board: {task.board_id[:8]}...)")


def seed_database():
    print("\n" + "=" * 50)
    print("🌱 SEEDING DATABASE")
    print("=" * 50 + "\n")

    # Initialize database
    init_db()

    # Clear existing data
    clear_database()

    # Seed data
    seed_taskboards()
    seed_tasks()

    # Summary
    board_count = taskboard_collection.count_documents({})
    task_count = task_collection.count_documents({})

    print("\n" + "=" * 50)
    print("✨ SEEDING COMPLETE!")
    print(f"📊 Created {board_count} taskboards and {task_count} tasks")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    seed_database()