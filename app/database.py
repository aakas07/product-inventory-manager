from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client = AsyncIOMotorClient(settings.MONGO_URI)
database = client[settings.DB_NAME]

products_collection = database.get_collection("products")
users_collection = database.get_collection("users")
