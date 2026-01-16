from pymongo import MongoClient
from pymongo.collection import Collection
from app.config import settings

# MongoDB Client and Database
client: MongoClient =  MongoClient(settings.mongodb_url)
db = client[settings.database_name]

# MongoDB Collections
task_collection: Collection = db[settings.tasks_collection]
taskboard_collection: Collection = db[settings.taskboards_collection]

def init_db():
    # MongoDB's create_index is idempotent - it won't recreate existing indexes

    #Task indexes
    task_collection.create_index("board_id")
    task_collection.create_index("is_done")
    task_collection.create_index("deadline")

    #Taskboard indexes
    taskboard_collection.create_index("project")
    taskboard_collection.create_index("is_done")
    taskboard_collection.create_index("deadline")

    print("Database indexes created successfully")

def close_db():
    client.close()

    print("Database connection closed")
