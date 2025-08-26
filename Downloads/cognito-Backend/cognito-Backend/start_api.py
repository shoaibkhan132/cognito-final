#!/usr/bin/env python3
"""
Cognito AI Search API Startup Script
Simple script to start the API with proper configuration
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv
import logging

# Configure logging
try:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
except Exception as e:
    print(f"Warning: Failed to configure logging: {e}")
    logger = None

# Load environment variables
try:
    load_dotenv()
except Exception as e:
    print(f"Warning: Failed to load environment variables: {e}")

def check_requirements():
    """Check if all required packages are installed"""
    try:
        import fastapi
        import uvicorn
        import openai
        import pydantic
        if logger:
            logger.info("All required packages are installed")
        print(" All required packages are installed")
        return True
    except ImportError as e:
        if logger:
            logger.error(f"Missing required package: {e}")
        print(f" Missing required package: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return False
    except Exception as e:
        if logger:
            logger.error(f"Error checking requirements: {e}")
        print(f" Error checking requirements: {e}")
        return False

def check_openai_key():
    """Check if OpenAI API key is configured"""
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            if logger:
                logger.warning("OpenAI API key not found")
            print(" OpenAI API key not found!")
            print("Please set your OpenAI API key:")
            print("  Windows: set OPENAI_API_KEY=your_key_here")
            print("  Linux/Mac: export OPENAI_API_KEY=your_key_here")
            print("  Or create a .env file with: OPENAI_API_KEY=your_key_here")
            return False
        else:
            if logger:
                logger.info("OpenAI API key configured")
            print(" OpenAI API key configured")
            return True
    except Exception as e:
        if logger:
            logger.error(f"Error checking OpenAI key: {e}")
        print(f" Error checking OpenAI key: {e}")
        return False

def check_mongodb_config():
    """Check if MongoDB configuration is available"""
    try:
        from drug_mongo_config import is_mongodb_available as is_drug_mongodb_available
        from company_mongo_config import is_mongodb_available as is_company_mongodb_available
        
        drug_status = is_drug_mongodb_available()
        company_status = is_company_mongodb_available()
        
        if drug_status and company_status:
            if logger:
                logger.info("MongoDB configuration available for both drug and company operations")
            print(" MongoDB configuration available for both drug and company operations")
            return True
        else:
            if logger:
                logger.warning("MongoDB configuration not fully available")
            print("  MongoDB configuration not fully available")
            print("   - Some features may not work without MongoDB")
            print("   - Check MONGODB_URI environment variable")
            return False
            
    except Exception as e:
        if logger:
            logger.error(f"Error checking MongoDB configuration: {e}")
        print(f" Error checking MongoDB configuration: {e}")
        return False

def check_database_files():
    """Check if required database files exist"""
    try:
        db_files = ["token_usage.db"]
        missing_files = []
        
        for db_file in db_files:
            if not os.path.exists(db_file):
                missing_files.append(db_file)
        
        if missing_files:
            if logger:
                logger.warning(f"Missing database files: {missing_files}")
            print(f"  Missing database files: {missing_files}")
            print("   - These will be created automatically when needed")
            return False
        else:
            if logger:
                logger.info("All database files present")
            print(" All database files present")
            return True
            
    except Exception as e:
        if logger:
            logger.error(f"Error checking database files: {e}")
        print(f" Error checking database files: {e}")
        return False

def start_api():
    """Start the FastAPI server"""
    try:
        if logger:
            logger.info("Starting Cognito AI Pharmaceutical Intelligence API...")
        print(" Starting Cognito AI Pharmaceutical Intelligence API...")
        print(" API Documentation will be available at: http://localhost:8000/docs")
        print(" Postman collection: Cognito_AI_Search_API.postman_collection.json")
        print("=" * 60)
        
        try:
            # Start the API server
            subprocess.run([
                sys.executable, "-m", "uvicorn", 
                "main:app", 
                "--host", "0.0.0.0", 
                "--port", "8000", 
                "--reload"
            ])
        except KeyboardInterrupt:
            if logger:
                logger.info("API server stopped by user")
            print("\n API server stopped")
        except subprocess.CalledProcessError as e:
            if logger:
                logger.error(f"Error starting API server: {e}")
            print(f" Error starting API server: {e}")
        except FileNotFoundError as e:
            if logger:
                logger.error(f"uvicorn not found: {e}")
            print(f" uvicorn not found. Please install: pip install uvicorn")
        except Exception as e:
            if logger:
                logger.error(f"Unexpected error starting API: {e}")
            print(f" Error starting API: {e}")
            
    except Exception as e:
        if logger:
            logger.error(f"Error in start_api function: {e}")
        print(f" Error in start_api function: {e}")

def main():
    """Main function"""
    try:
        if logger:
            logger.info("Cognito AI Pharmaceutical Intelligence API startup initiated")
        print(" Cognito AI Pharmaceutical Intelligence API")
        print("=" * 60)
        
        # Check requirements
        if not check_requirements():
            if logger:
                logger.error("Requirements check failed")
            sys.exit(1)
        
        # Check OpenAI configuration
        openai_configured = check_openai_key()
        if not openai_configured:
            if logger:
                logger.warning("OpenAI not configured - API will start but OpenAI features won't work")
            print("\n  API will start but OpenAI features won't work without the API key")
            print("You can still test the health and info endpoints")
            
            try:
                response = input("\nContinue anyway? (y/N): ")
                if response.lower() != 'y':
                    if logger:
                        logger.info("User chose to exit due to missing OpenAI key")
                    sys.exit(1)
            except KeyboardInterrupt:
                if logger:
                    logger.info("User interrupted startup")
                print("\n Startup cancelled")
                sys.exit(1)
            except Exception as e:
                if logger:
                    logger.error(f"Error getting user input: {e}")
                print(f" Error getting user input: {e}")
                sys.exit(1)
        
        # Check MongoDB configuration
        try:
            check_mongodb_config()
        except Exception as e:
            if logger:
                logger.error(f"Error checking MongoDB config: {e}")
            print(f" Error checking MongoDB config: {e}")
        
        # Check database files
        try:
            check_database_files()
        except Exception as e:
            if logger:
                logger.error(f"Error checking database files: {e}")
            print(f" Error checking database files: {e}")
        
        # Start the API
        try:
            start_api()
        except Exception as e:
            if logger:
                logger.error(f"Error in main function: {e}")
            print(f" Error in main function: {e}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        if logger:
            logger.info("Application interrupted by user")
        print("\n Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        if logger:
            logger.error(f"Unexpected error in main: {e}")
        print(f" Unexpected error in main: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 