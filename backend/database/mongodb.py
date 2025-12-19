from motor.motor_asyncio import AsyncIOMotorClient
from config import settings
import logging

logger = logging.getLogger(__name__)


class MongoDB:
    client: AsyncIOMotorClient = None
    db = None


mongodb = MongoDB()


async def connect_to_mongo():
    """Connect to MongoDB"""
    try:
        logger.info(f"Connecting to MongoDB at {settings.MONGODB_URL}")
        mongodb.client = AsyncIOMotorClient(settings.MONGODB_URL)
        mongodb.db = mongodb.client[settings.MONGODB_DB_NAME]
        
        # Test connection
        await mongodb.client.admin.command('ping')
        logger.info("Successfully connected to MongoDB")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongo_connection():
    """Close MongoDB connection"""
    try:
        if mongodb.client:
            mongodb.client.close()
            logger.info("MongoDB connection closed")
    except Exception as e:
        logger.error(f"Error closing MongoDB connection: {e}")


async def create_indexes():
    """Create database indexes for performance"""
    try:
        # Users collection indexes
        await mongodb.db.users.create_index("email", unique=True)
        
        # Companies collection indexes
        await mongodb.db.companies.create_index("name")
        await mongodb.db.companies.create_index("ticker", unique=True, sparse=True)
        
        # ESG documents collection indexes
        await mongodb.db.esg_documents.create_index("company_id")
        await mongodb.db.esg_documents.create_index([("company_id", 1), ("created_at", -1)])
        
        # ESG scores collection indexes
        await mongodb.db.esg_scores.create_index("company_id")
        await mongodb.db.esg_scores.create_index([("company_id", 1), ("created_at", -1)])
        
        # ESG analyses collection indexes
        await mongodb.db.esg_analyses.create_index("company_id")
        await mongodb.db.esg_analyses.create_index("document_id")
        
        logger.info("Database indexes created successfully")
        
    except Exception as e:
        logger.error(f"Error creating indexes: {e}")


def get_database():
    """Get database instance"""
    return mongodb.db
