"""
MongoDB Configuration for Company Search Operations
Handles company search data storage and retrieval
"""
import os
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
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

def generate_unique_company_report_id(company_name: str) -> str:
    """
    Generate a unique report ID for company searches
    
    Format: COMPANY_REPORT_{company_name}_{timestamp}_{uuid}
    """
    try:
        timestamp = int(datetime.utcnow().timestamp())
        unique_uuid = str(uuid.uuid4())[:8]  # First 8 characters of UUID
        clean_company_name = company_name.upper().replace(' ', '_').replace('-', '_').replace('.', '_')
        
        report_id = f"COMPANY_REPORT_{clean_company_name}_{timestamp}_{unique_uuid}"
        
        if logger:
            logger.info(f"Generated unique company report ID: {report_id}")
        
        return report_id
    except Exception as e:
        if logger:
            logger.error(f"Error generating company report ID: {e}")
        # Fallback to timestamp-based ID
        timestamp = int(datetime.utcnow().timestamp())
        return f"COMPANY_REPORT_{timestamp}_{uuid.uuid4().hex[:8]}"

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
        db_name = os.getenv("MONGODB_DB_NAME", "pharmacygenius")
        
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
            print(f"MongoDB initialized successfully - Database: {db_name}")
            return True
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            if logger:
                logger.error(f"MongoDB connection failed: {e}")
            print(f"MongoDB connection failed: {e}")
            return False
            
    except Exception as e:
        if logger:
            logger.error(f"Error initializing MongoDB: {e}")
        print(f"Error initializing MongoDB: {e}")
        return False

def get_company_reports_collection():
    """Get the company reports collection"""
    if not mongo_initialized:
        if not initialize_mongodb():
            return None
    
    try:
        return db.company_reports
    except Exception as e:
        if logger:
            logger.error(f"Error getting company reports collection: {e}")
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

def save_company_search(data: dict) -> str:
    """
    Saves company search data to the database and returns a report ID.
    
    Args:
        data (dict): Company search data containing:
            - company_name: str
            - report_content: str
            - created_at: datetime
            - source: str
            - user_id: str (optional)
            - search_parameters: dict (optional)
    
    Returns:
        str: Generated report ID
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        # Generate unique report ID
        report_id = generate_unique_company_report_id(data.get('company_name', 'Unknown'))
        
        # Prepare document for MongoDB
        document = {
            "_id": report_id,
            "company_name": data.get('company_name'),
            "report_content": data.get('report_content'),
            "created_at": data.get('created_at', datetime.utcnow()),
            "updated_at": datetime.utcnow(),
            "source": data.get('source', 'GPT-4o Search Preview'),
            "user_id": data.get('user_id'),
            "search_parameters": data.get('search_parameters', {}),
            "status": "completed",
            "version": "1.0"
        }
        
        # Insert document
        result = collection.insert_one(document)
        
        if logger:
            logger.info(f"Company search report saved with ID: {report_id}")
        
        return report_id
        
    except DuplicateKeyError:
        if logger:
            logger.warning(f"Duplicate report ID generated, retrying: {report_id}")
        # Retry with a new ID
        data['retry'] = True
        return save_company_search(data)
        
    except Exception as e:
        if logger:
            logger.error(f"Error saving company search report: {e}")
        raise Exception(f"Failed to save company search report: {str(e)}")

def get_company_search_by_report_id(report_id: str) -> Optional[dict]:
    """
    Retrieves a company search report by ID.
    
    Args:
        report_id (str): The report ID to retrieve
    
    Returns:
        Optional[dict]: The report data or None if not found
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        document = collection.find_one({"_id": report_id})
        
        if document:
            # Convert ObjectId to string for JSON serialization
            if '_id' in document:
                document['_id'] = str(document['_id'])
            
            if logger:
                logger.info(f"Retrieved company search report: {report_id}")
            
            return document
        
        if logger:
            logger.warning(f"Company search report not found: {report_id}")
        
        return None
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company search report: {e}")
        return None

def get_company_searches_by_company_name(company_name: str, limit: int = 10) -> List[dict]:
    """
    Retrieves company search reports by company name.
    
    Args:
        company_name (str): The company name to search for
        limit (int): Maximum number of results to return
    
    Returns:
        List[dict]: List of matching reports
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        # Case-insensitive search
        cursor = collection.find(
            {"company_name": {"$regex": company_name, "$options": "i"}}
        ).sort("created_at", -1).limit(limit)
        
        documents = list(cursor)
        
        # Convert ObjectIds to strings
        for doc in documents:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
        
        if logger:
            logger.info(f"Retrieved {len(documents)} company search reports for: {company_name}")
        
        return documents
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company searches by name: {e}")
        return []

def update_company_search(report_id: str, updates: dict) -> bool:
    """
    Updates a company search report by ID.
    
    Args:
        report_id (str): The report ID to update
        updates (dict): Dictionary of fields to update
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        # Add updated_at timestamp
        updates['updated_at'] = datetime.utcnow()
        
        result = collection.update_one(
            {"_id": report_id},
            {"$set": updates}
        )
        
        if result.matched_count > 0:
            if logger:
                logger.info(f"Updated company search report: {report_id}")
            return True
        else:
            if logger:
                logger.warning(f"Company search report not found for update: {report_id}")
            return False
        
    except Exception as e:
        if logger:
            logger.error(f"Error updating company search report: {e}")
        return False

def delete_company_search(report_id: str) -> bool:
    """
    Deletes a company search report by ID.
    
    Args:
        report_id (str): The report ID to delete
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        result = collection.delete_one({"_id": report_id})
        
        if result.deleted_count > 0:
            if logger:
                logger.info(f"Deleted company search report: {report_id}")
            return True
        else:
            if logger:
                logger.warning(f"Company search report not found for deletion: {report_id}")
            return False
        
    except Exception as e:
        if logger:
            logger.error(f"Error deleting company search report: {e}")
        return False

def get_all_company_reports(limit: int = 50, skip: int = 0) -> List[dict]:
    """
    Retrieves all company search reports with pagination.
    
    Args:
        limit (int): Maximum number of results to return
        skip (int): Number of results to skip
    
    Returns:
        List[dict]: List of reports
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        cursor = collection.find().sort("created_at", -1).skip(skip).limit(limit)
        
        documents = list(cursor)
        
        # Convert ObjectIds to strings
        for doc in documents:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
        
        if logger:
            logger.info(f"Retrieved {len(documents)} company search reports")
        
        return documents
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving all company reports: {e}")
        return []

def get_company_reports_by_user_id(user_id: str, limit: int = 50) -> List[dict]:
    """
    Retrieves company search reports for a specific user.
    
    Args:
        user_id (str): User ID to filter reports by
        limit (int): Maximum number of results to return
    
    Returns:
        List[dict]: List of reports for the user
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        cursor = collection.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
        
        documents = list(cursor)
        
        # Convert ObjectIds to strings
        for doc in documents:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
        
        if logger:
            logger.info(f"Retrieved {len(documents)} company search reports for user: {user_id}")
        
        return documents
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company reports for user {user_id}: {e}")
        return []

def get_company_reports_by_date_range(start_date: datetime, end_date: datetime) -> List[dict]:
    """
    Retrieves company search reports within a date range.
    
    Args:
        start_date (datetime): Start date for the range
        end_date (datetime): End date for the range
    
    Returns:
        List[dict]: List of reports within the date range
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        cursor = collection.find({
            "created_at": {
                "$gte": start_date,
                "$lte": end_date
            }
        }).sort("created_at", -1)
        
        documents = list(cursor)
        
        # Convert ObjectIds to strings
        for doc in documents:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
        
        if logger:
            logger.info(f"Retrieved {len(documents)} company search reports between {start_date} and {end_date}")
        
        return documents
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company reports by date range: {e}")
        return []

def create_company_reports_indexes():
    """
    Creates indexes for the company_reports collection to improve query performance.
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        # Create indexes
        collection.create_index("company_name")
        collection.create_index("created_at")
        collection.create_index("user_id")
        collection.create_index([("company_name", 1), ("created_at", -1)])
        
        if logger:
            logger.info("Created indexes for company_reports collection")
        
        return True
        
    except Exception as e:
        if logger:
            logger.error(f"Error creating company reports indexes: {e}")
        return False

def get_company_reports_stats() -> dict:
    """
    Gets statistics about the company reports collection.
    
    Returns:
        dict: Statistics including total count, recent reports, etc.
    """
    try:
        collection = get_company_reports_collection()
        if collection is None:
            raise Exception("Failed to get company reports collection")
        
        total_count = collection.count_documents({})
        
        # Get recent reports (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_count = collection.count_documents({"created_at": {"$gte": week_ago}})
        
        # Get unique companies
        unique_companies = len(collection.distinct("company_name"))
        
        stats = {
            "total_reports": total_count,
            "recent_reports": recent_count,
            "unique_companies": unique_companies,
            "collection_name": "company_reports"
        }
        
        if logger:
            logger.info(f"Retrieved company reports stats: {stats}")
        
        return stats
        
    except Exception as e:
        if logger:
            logger.error(f"Error getting company reports stats: {e}")
        return {}

# Initialize MongoDB when module is imported
if __name__ == "__main__":
    # Test the setup
    print("Testing MongoDB setup for company reports...")
    
    if initialize_mongodb():
        print("✓ MongoDB initialized successfully")
        
        # Create indexes
        if create_company_reports_indexes():
            print("✓ Indexes created successfully")
        
        # Get stats
        stats = get_company_reports_stats()
        print(f"✓ Collection stats: {stats}")
        
    else:
        print("✗ Failed to initialize MongoDB")
else:
    # Initialize when imported as module
    initialize_mongodb()
