"""
MongoDB Configuration for Drug Search Operations
Handles drug search data storage and retrieval
"""
import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from functools import wraps
import uuid
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, DuplicateKeyError
from bson import ObjectId
from dotenv import load_dotenv

# Load environment variables
try:
    load_dotenv()
except Exception as e:
    print(f"Warning: Failed to load environment variables: {e}")

# Configure logging
try:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
except Exception as e:
    print(f"Warning: Failed to configure logging: {e}")

# Global variables
client = None
db = None
mongo_initialized = False

def convert_objectids_to_strings(data):
    """Convert ObjectIds to strings for JSON serialization"""
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, ObjectId):
                data[key] = str(value)
            elif isinstance(value, (dict, list)):
                convert_objectids_to_strings(value)
    elif isinstance(data, list):
        for item in data:
            convert_objectids_to_strings(item)
    return data

def generate_unique_report_id(user_id: str, drug_name: str) -> str:
    """
    Generate a unique report ID for drug searches
    
    Format: REPORT_{user_id}_{drug_name}_{timestamp}_{uuid}
    """
    try:
        timestamp = int(datetime.utcnow().timestamp())
        unique_uuid = str(uuid.uuid4())[:8]  # First 8 characters of UUID
        clean_drug_name = drug_name.upper().replace(' ', '_').replace('-', '_')
        clean_user_id = user_id.replace(' ', '_').replace('-', '_')
        
        report_id = f"REPORT_{clean_user_id}_{clean_drug_name}_{timestamp}_{unique_uuid}"
        
        if logger:
            logger.info(f"Generated unique report ID: {report_id}")
        
        return report_id
    except Exception as e:
        if logger:
            logger.error(f"Error generating report ID: {e}")
        # Fallback to timestamp-based ID
        timestamp = int(datetime.utcnow().timestamp())
        return f"REPORT_{timestamp}_{uuid.uuid4().hex[:8]}"

def initialize_mongodb():
    """Initialize MongoDB connection with error handling"""
    global client, db, mongo_initialized
    
    try:
        # Check if already initialized
        if mongo_initialized:
            if logger:
                logger.info("MongoDB already initialized")
            return True
        
        # Get MongoDB connection string from environment
        mongo_uri = os.getenv("MONGODB_URI")
        if not mongo_uri:
            if logger:
                logger.warning("MONGODB_URI not found in environment variables")
            print("Warning: MONGODB_URI not found in environment variables")
            return False
        
        # Get database name from environment
        db_name = os.getenv("MONGODB_DB_NAME", "cognitoai")
        
        try:
            # Create MongoDB client with timeout
            client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
            
            # Test connection
            client.admin.command('ping')
            
            # Get database
            db = client[db_name]
            
            mongo_initialized = True
            if logger:
                logger.info(f"MongoDB initialized successfully - Database: {db_name}")
            print(f" MongoDB initialized successfully - Database: {db_name}")
            return True
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            if logger:
                logger.error(f"MongoDB connection failed: {e}")
            print(f" MongoDB connection failed: {e}")
            return False
        except Exception as e:
            if logger:
                logger.error(f"Error initializing MongoDB: {e}")
            print(f" Error initializing MongoDB: {e}")
            return False
            
    except Exception as e:
        if logger:
            logger.error(f"MongoDB initialization failed: {e}")
        print(f" MongoDB initialization failed: {e}")
        mongo_initialized = False
        return False

# Try to initialize MongoDB
try:
    initialize_mongodb()
except Exception as e:
    if logger:
        logger.error(f"Error during MongoDB initialization: {e}")
    print(f"Error during MongoDB initialization: {e}")

def get_mongodb_client():
    """Get the MongoDB client"""
    global client, mongo_initialized
    
    try:
        # Check if MongoDB is initialized
        if not mongo_initialized or client is None:
            # Try to initialize if not already done
            if not initialize_mongodb():
                return None
        
        return client
        
    except Exception as e:
        if logger:
            logger.error(f"Error getting MongoDB client: {e}")
        return None

def get_mongodb_db():
    """Get the MongoDB database"""
    global db, mongo_initialized
    
    try:
        # Check if MongoDB is initialized
        if not mongo_initialized or db is None:
            # Try to initialize if not already done
            if not initialize_mongodb():
                return None
        
        return db
        
    except Exception as e:
        if logger:
            logger.error(f"Error getting MongoDB database: {e}")
        return None

def is_mongodb_available():
    """Check if MongoDB is available and configured"""
    global client, mongo_initialized
    
    try:
        # Check if MongoDB is initialized
        if not mongo_initialized or client is None:
            # Try to initialize if not already done
            if not initialize_mongodb():
                return False
        
        # Test connection
        client.admin.command('ping')
        return True
        
    except Exception as e:
        if logger:
            logger.error(f"MongoDB not available: {e}")
        print(f"MongoDB not available: {e}")
        return False

def safe_mongodb_operation(func):
    """Decorator to safely handle MongoDB operations"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            # Check if MongoDB is available before executing
            if not is_mongodb_available():
                if logger:
                    logger.warning("MongoDB not available for operation")
                return None
            
            return func(*args, **kwargs)
        except Exception as e:
            if logger:
                logger.error(f"MongoDB operation failed: {e}")
            print(f"MongoDB operation failed: {e}")
            return None
    return wrapper

def test_mongodb_connection():
    """Test MongoDB connection and return status"""
    try:
        if not is_mongodb_available():
            return {
                "status": "error",
                "message": "MongoDB not available",
                "details": "MongoDB initialization failed or connection string not found"
            }
        
        # Try a simple operation
        try:
            db = get_mongodb_db()
            if db is not None:
                # Test with a simple collection operation
                test_collection = db.test_connection
                test_collection.insert_one({"test": "connection", "timestamp": datetime.utcnow()})
                test_collection.delete_one({"test": "connection"})
                
                return {
                    "status": "success",
                    "message": "MongoDB connection successful",
                    "details": "Database is accessible and responding"
                }
            else:
                return {
                    "status": "error",
                    "message": "MongoDB database not available",
                    "details": "Database object is None"
                }
        except Exception as e:
            return {
                "status": "error",
                "message": "MongoDB connection failed",
                "details": str(e)
            }
            
    except Exception as e:
        if logger:
            logger.error(f"Error testing MongoDB connection: {e}")
        return {
            "status": "error",
            "message": "MongoDB connection test failed",
            "details": str(e)
        }

def get_mongodb_status():
    """Get comprehensive MongoDB status"""
    try:
        status = {
            "initialized": mongo_initialized,
            "client_available": client is not None,
            "db_available": db is not None,
            "connection_string_exists": bool(os.getenv("MONGODB_URI")),
            "database_name": os.getenv("MONGODB_DB_NAME", "cognitoai"),
            "connection_test": test_mongodb_connection()
        }
        
        if logger:
            logger.info(f"MongoDB status: {status}")
        
        return status
        
    except Exception as e:
        if logger:
            logger.error(f"Error getting MongoDB status: {e}")
        return {
            "initialized": False,
            "client_available": False,
            "db_available": False,
            "connection_string_exists": False,
            "database_name": "unknown",
            "connection_test": {
                "status": "error",
                "message": "Status check failed",
                "details": str(e)
            }
        }

# MongoDB Collection Operations
def get_collection(collection_name: str):
    """Get a MongoDB collection with error handling"""
    try:
        db = get_mongodb_db()
        if db is None:
            if logger:
                logger.error("MongoDB database not available")
            return None
        
        return db[collection_name]
        
    except Exception as e:
        if logger:
            logger.error(f"Error getting collection {collection_name}: {e}")
        return None

@safe_mongodb_operation
def insert_document(collection_name: str, document: Dict[str, Any]) -> Optional[str]:
    """Insert a document into MongoDB collection"""
    try:
        collection = get_collection(collection_name)
        if collection is None:
            return None
        
        # Add timestamp if not present
        if "created_at" not in document:
            document["created_at"] = datetime.utcnow()
        
        result = collection.insert_one(document)
        
        if logger:
            logger.info(f"Document inserted into {collection_name} with ID: {result.inserted_id}")
        
        return str(result.inserted_id)
        
    except DuplicateKeyError as e:
        if logger:
            logger.error(f"Duplicate key error in {collection_name}: {e}")
        raise
    except Exception as e:
        if logger:
            logger.error(f"Error inserting document into {collection_name}: {e}")
        raise

@safe_mongodb_operation
def find_documents(collection_name: str, filter_dict: Dict[str, Any] = None, limit: int = None) -> List[Dict[str, Any]]:
    """Find documents in MongoDB collection"""
    try:
        collection = get_collection(collection_name)
        if collection is None:
            return []
        
        if filter_dict is None:
            filter_dict = {}
        
        cursor = collection.find(filter_dict)
        
        if limit:
            cursor = cursor.limit(limit)
        
        documents = list(cursor)
        
        # Convert ObjectId to string for JSON serialization
        for doc in documents:
            if "_id" in doc:
                doc["_id"] = str(doc["_id"])
        
        if logger:
            logger.info(f"Found {len(documents)} documents in {collection_name}")
        
        return documents
        
    except Exception as e:
        if logger:
            logger.error(f"Error finding documents in {collection_name}: {e}")
        return []

@safe_mongodb_operation
def find_one_document(collection_name: str, filter_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Find one document in MongoDB collection"""
    try:
        collection = get_collection(collection_name)
        if collection is None:
            return None
        
        document = collection.find_one(filter_dict)
        
        if document and "_id" in document:
            document["_id"] = str(document["_id"])
        
        if logger:
            logger.info(f"Found document in {collection_name}: {document is not None}")
        
        return document
        
    except Exception as e:
        if logger:
            logger.error(f"Error finding document in {collection_name}: {e}")
        return None

@safe_mongodb_operation
def update_document(collection_name: str, filter_dict: Dict[str, Any], update_dict: Dict[str, Any]) -> bool:
    """Update a document in MongoDB collection"""
    try:
        collection = get_collection(collection_name)
        if collection is None:
            return False
        
        # Add updated timestamp
        update_dict["updated_at"] = datetime.utcnow()
        
        result = collection.update_one(filter_dict, {"$set": update_dict})
        
        if logger:
            logger.info(f"Updated {result.modified_count} document(s) in {collection_name}")
        
        return result.modified_count > 0
        
    except Exception as e:
        if logger:
            logger.error(f"Error updating document in {collection_name}: {e}")
        return False

@safe_mongodb_operation
def delete_document(collection_name: str, filter_dict: Dict[str, Any]) -> bool:
    """Delete a document from MongoDB collection"""
    try:
        collection = get_collection(collection_name)
        if collection is None:
            return False
        
        result = collection.delete_one(filter_dict)
        
        if logger:
            logger.info(f"Deleted {result.deleted_count} document(s) from {collection_name}")
        
        return result.deleted_count > 0
        
    except Exception as e:
        if logger:
            logger.error(f"Error deleting document from {collection_name}: {e}")
        return False

@safe_mongodb_operation
def count_documents(collection_name: str, filter_dict: Dict[str, Any] = None) -> int:
    """Count documents in MongoDB collection"""
    try:
        collection = get_collection(collection_name)
        if collection is None:
            return 0
        
        if filter_dict is None:
            filter_dict = {}
        
        count = collection.count_documents(filter_dict)
        
        if logger:
            logger.info(f"Counted {count} documents in {collection_name}")
        
        return count
        
    except Exception as e:
        if logger:
            logger.error(f"Error counting documents in {collection_name}: {e}")
        return 0

# Specific operations for drug searches
def save_drug_search(user_id: str, drug_name: str, search_data: Dict[str, Any], custom_report_id: str = None) -> Optional[str]:
    """Save drug search to MongoDB with unique report ID"""
    try:
        # Generate unique report ID
        report_id = custom_report_id or generate_unique_report_id(user_id, drug_name)
        
        # Prepare document
        document = {
            "user_id": user_id,
            "drug_name": drug_name,
            "report_id": report_id,
            "search_data": search_data,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Insert into MongoDB
        doc_id = insert_document("drug_searches", document)
        
        if doc_id:
            if logger:
                logger.info(f"Drug search saved with report ID: {report_id}")
            return report_id
        else:
            if logger:
                logger.error("Failed to save drug search to MongoDB")
            return None
            
    except Exception as e:
        if logger:
            logger.error(f"Error saving drug search: {e}")
        return None

def get_drug_search_by_report_id(report_id: str) -> Optional[Dict[str, Any]]:
    """Get drug search by report ID or ObjectId"""
    try:
        # First try to search by report_id field
        result = find_one_document("drug_searches", {"report_id": report_id})
        if result:
            if logger:
                logger.info(f"Found drug search by report_id: {report_id}")
            return result
        
        # If not found, try to search by ObjectId
        try:
            from bson import ObjectId
            object_id = ObjectId(report_id)
            result = find_one_document("drug_searches", {"_id": object_id})
            if result:
                if logger:
                    logger.info(f"Found drug search by ObjectId: {report_id}")
                return result
        except Exception as e:
            if logger:
                logger.info(f"Not a valid ObjectId: {report_id}, trying report_id field. Error: {e}")
        
        # If still not found, return None
        if logger:
            logger.warning(f"Drug search not found for ID: {report_id}")
        return None
        
    except Exception as e:
        if logger:
            logger.error(f"Error getting drug search by report ID {report_id}: {e}")
        return None

def get_drug_searches_by_user(user_id: str, limit: int = None) -> List[Dict[str, Any]]:
    """Get all drug searches for a user"""
    try:
        return find_documents("drug_searches", {"user_id": user_id}, limit)
    except Exception as e:
        if logger:
            logger.error(f"Error getting drug searches for user {user_id}: {e}")
        return []

def get_drug_searches_by_drug(drug_name: str, limit: int = None) -> List[Dict[str, Any]]:
    """Get all drug searches for a specific drug"""
    try:
        return find_documents("drug_searches", {"drug_name": drug_name}, limit)
    except Exception as e:
        if logger:
            logger.error(f"Error getting drug searches for drug {drug_name}: {e}")
        return []

def update_drug_search(report_id: str, update_data: Dict[str, Any]) -> bool:
    """Update drug search by report ID or ObjectId"""
    try:
        # First try to update by report_id field
        result = update_document("drug_searches", {"report_id": report_id}, update_data)
        if result:
            return True
        
        # If not found, try to update by ObjectId
        try:
            from bson import ObjectId
            object_id = ObjectId(report_id)
            result = update_document("drug_searches", {"_id": object_id}, update_data)
            return result
        except Exception as e:
            if logger:
                logger.info(f"Not a valid ObjectId: {report_id}, trying report_id field. Error: {e}")
        
        return False
        
    except Exception as e:
        if logger:
            logger.error(f"Error updating drug search {report_id}: {e}")
        return False

def delete_drug_search(report_id: str) -> bool:
    """Delete drug search by report ID or ObjectId"""
    try:
        # First try to delete by report_id field
        result = delete_document("drug_searches", {"report_id": report_id})
        if result:
            return True
        
        # If not found, try to delete by ObjectId
        try:
            from bson import ObjectId
            object_id = ObjectId(report_id)
            result = delete_document("drug_searches", {"_id": object_id})
            return result
        except Exception as e:
            if logger:
                logger.info(f"Not a valid ObjectId: {report_id}, trying report_id field. Error: {e}")
        
        return False
        
    except Exception as e:
        if logger:
            logger.error(f"Error deleting drug search {report_id}: {e}")
        return False

# Database initialization
def initialize_collections():
    """Initialize MongoDB collections with indexes"""
    try:
        db = get_mongodb_db()
        if db is None:
            if logger:
                logger.error("MongoDB database not available for collection initialization")
            return False
        
        # Create collections if they don't exist
        collections = ["drug_searches", "token_usage"]
        
        for collection_name in collections:
            if collection_name not in db.list_collection_names():
                db.create_collection(collection_name)
                if logger:
                    logger.info(f"Created collection: {collection_name}")
        
        # Create indexes for better performance
        try:
            # Drug searches indexes
            drug_searches = db.drug_searches
            drug_searches.create_index("report_id", unique=True)
            drug_searches.create_index("user_id")
            drug_searches.create_index("drug_name")
            drug_searches.create_index("created_at")
            
            # Token usage indexes
            token_usage = db.token_usage
            token_usage.create_index("timestamp")
            token_usage.create_index("drug_name")
            token_usage.create_index("user_id")
            
            if logger:
                logger.info("MongoDB indexes created successfully")
            
        except Exception as e:
            if logger:
                logger.warning(f"Error creating indexes (may already exist): {e}")
        
        return True
        
    except Exception as e:
        if logger:
            logger.error(f"Error initializing collections: {e}")
        return False

# Initialize collections on module load
try:
    initialize_collections()
except Exception as e:
    if logger:
        logger.error(f"Error during collection initialization: {e}")
    print(f"Error during collection initialization: {e}")
