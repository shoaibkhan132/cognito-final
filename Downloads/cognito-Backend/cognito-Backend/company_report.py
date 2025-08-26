"""
Cognito AI Company Search API
FastAPI application for company search using GPT-4o Search Preview
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import json
import logging
from openai import AsyncOpenAI
from dotenv import load_dotenv
# --- MongoDB Configuration ---
from company_mongo_config import (
    save_company_search,
    get_company_search_by_report_id,
    get_company_searches_by_company_name,
    update_company_search,
    delete_company_search,
    get_all_company_reports,
    get_company_reports_stats
)
from company_prompts import create_company_search_prompt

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

# MongoDB functions are now imported from company_mongo_config.py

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
    logger = None

# Initialize FastAPI app with custom docs
try:
    app = FastAPI(
        title="Cognito AI Company Search API",
        description="""
        ## Cognito AI Company Search API with GPT-4o Search Preview
        
        This API provides comprehensive company information and drug pipeline analysis 
        by leveraging the advanced search capabilities of GPT-4o Search Preview.
        """,
        version="1.0.0",
        contact={
            "name": "Cognito Team",
            "email": "contact@cognito.ai",
        },
        license_info={
            "name": "Proprietary",
            "url": "https://cognito.ai/license",
        },
    )
except Exception as e:
    if logger:
        logger.error(f"Failed to initialize FastAPI app: {e}")
    app = None
    
# Configure CORS
origins = [
    "*",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OpenAI client
openai_client = None
try:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        openai_client = AsyncOpenAI(api_key=api_key)
        if logger:
            logger.info("Async OpenAI client initialized successfully")
    else:
        if logger:
            logger.warning("OPENAI_API_KEY not found in environment variables.")
except Exception as e:
    if logger:
        logger.error(f"Error initializing OpenAI client: {e}")
    openai_client = None

# --- Pydantic Models for API Requests and Responses ---
class CompanySearchRequest(BaseModel):
    """Request model for company search"""
    company_name: str = Field(..., min_length=1, max_length=100, description="Name of the company to search for")

class APIResponse(BaseModel):
    """Standard API response model"""
    success: bool
    data: Optional[Dict[str, Any]]
    message: str
    processing_time: Optional[float] = None
    
class CompanySearchUpdate(BaseModel):
    """Model for updating an existing company search report"""
    updates: Dict[str, Any]

# --- Prompt Functions ---
# Company search prompt function is now imported from company_prompts.py

# --- API Endpoints ---
@app.post("/search/company", response_model=APIResponse, tags=["Company Search"])
async def search_company(request: CompanySearchRequest):
    """
    Generates a detailed company report using GPT-4o Search Preview.
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        search_prompt = create_company_search_prompt(company_name=request.company_name)
        
        response = await openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {"role": "system", "content": "You are a specialized AI assistant that provides structured company reports based on web search results."},
                {"role": "user", "content": search_prompt}
            ],
            max_tokens=2000
        )
        
        company_info_text = response.choices[0].message.content.strip()
        
        # Save the report to the database
        report_data = {
            "company_name": request.company_name,
            "report_content": company_info_text,
            "created_at": datetime.now(),
            "source": "GPT-4o Search Preview"
        }
        report_id = save_company_search(report_data)
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "report_content": company_info_text,
            },
            message=f"Company search report for '{request.company_name}' generated successfully.",
            processing_time=(datetime.now() - start_time).total_seconds()
        )
        
    except Exception as e:
        if logger:
            logger.error(f"OpenAI API call for company search failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(e)}"
        )

@app.get("/search/company/{report_id}", response_model=APIResponse, tags=["Company Search"])
async def get_company_report(report_id: str):
    """Retrieve a previously generated company report by its ID."""
    try:
        if logger:
            logger.info(f"Attempting to retrieve report with ID: {report_id}")
        
        report = get_company_search_by_report_id(report_id)
        
        if report is None:
            if logger:
                logger.warning(f"Report not found for ID: {report_id}")
            raise HTTPException(status_code=404, detail="Report not found.")
        
        if logger:
            logger.info(f"Successfully retrieved report for ID: {report_id}")
        
        # Convert ObjectIds to strings for JSON serialization
        report = convert_objectids_to_strings(report)
        
        return APIResponse(
            success=True,
            data={"report": report},
            message="Report retrieved successfully.",
            processing_time=0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving report {report_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.put("/search/company/{report_id}", response_model=APIResponse, tags=["Company Search"])
async def update_company_report(report_id: str, request: CompanySearchUpdate):
    """Update a specific company report by ID."""
    if update_company_search(report_id, request.updates) is False:
        raise HTTPException(status_code=404, detail="Report not found or could not be updated.")
    
    return APIResponse(
        success=True,
        data={"report_id": report_id},
        message="Report updated successfully.",
        processing_time=0
    )

@app.delete("/search/company/{report_id}", response_model=APIResponse, tags=["Company Search"])
async def delete_company_report(report_id: str):
    """Delete a company report by ID."""
    if delete_company_search(report_id) is False:
        raise HTTPException(status_code=404, detail="Report not found or could not be deleted.")
    
    return APIResponse(
        success=True,
        data={"report_id": report_id},
        message="Report deleted successfully.",
        processing_time=0
    )

@app.get("/debug/company-reports", tags=["Debug"])
async def debug_company_reports():
    """Debug endpoint to check what's in the database"""
    try:
        if db is None:
            return {"error": "Database not initialized"}
        
        # Get all reports
        all_reports = list(db.company_reports.find({}, {"_id": 1, "company_name": 1, "report_id": 1, "created_at": 1}))
        
        # Convert ObjectIds to strings for JSON serialization
        for report in all_reports:
            if "_id" in report:
                report["_id"] = str(report["_id"])
        
        return {
            "total_reports": len(all_reports),
            "reports": all_reports,
            "database_name": db.name,
            "collection_name": "company_reports"
        }
        
    except Exception as e:
        if logger:
            logger.error(f"Debug error: {e}")
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)