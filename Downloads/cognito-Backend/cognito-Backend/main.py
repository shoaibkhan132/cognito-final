"""
Cognito AI Main API
FastAPI application for drug and company search using GPT-4o Search Preview
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import json
import logging
from openai import OpenAI
from dotenv import load_dotenv

# Import drug-related modules
from drug_prompts import (
    create_drug_search_prompt, 
    create_market_analysis_prompt, 
    create_formulation_analysis_prompt, 
    create_pharmacokinetic_analysis_prompt
)
from drug_mongo_config import (
    save_drug_search, 
    get_drug_search_by_report_id, 
    get_drug_searches_by_user, 
    get_drug_searches_by_drug,
    update_drug_search,
    delete_drug_search,
    is_mongodb_available as is_drug_mongodb_available,
    generate_unique_report_id
)

# Import company-related modules
from company_prompts import (
    create_company_search_prompt,
    create_company_market_analysis_prompt,
    create_company_formulation_analysis_prompt,
    create_company_pharmacokinetic_analysis_prompt
)
from company_mongo_config import (
    save_company_search,
    get_company_search_by_report_id,
    get_company_searches_by_company_name,
    update_company_search,
    delete_company_search,
    get_all_company_reports,
    get_company_reports_by_user_id,
    get_company_reports_stats
)

# Import LangChain agent
try:
    from langchain_agent import create_drug_report_agent, generate_drug_report_with_agent, validate_and_enhance_report_with_agent, validate_and_enhance_market_analysis_with_agent, validate_and_enhance_formulation_analysis_with_agent, validate_and_enhance_pharmacokinetic_analysis_with_agent
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("Warning: LangChain not available. Using OpenAI search preview instead.")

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
        title="Cognito AI Pharmaceutical Intelligence API",
        description="""
        ## Cognito AI Pharmaceutical Intelligence API
        
        A comprehensive pharmaceutical intelligence platform that provides:
        
        ### Drug Analysis Features:
        - **Comprehensive Drug Information**: Detailed drug profiles with formulations, manufacturers, and clinical data
        - **Market Analysis**: Market size, competitive landscape, regulatory status, and commercial opportunities
        - **Formulation Analysis**: Current formulations, physicochemical properties, delivery challenges, and opportunities
        - **Pharmacokinetic Analysis**: ADME properties, drug interactions, PK/PD relationships, and clinical implications
        
        ### Company Analysis Features:
        - **Company Drug Portfolio**: Comprehensive analysis of pharmaceutical company drug portfolios
        - **Market Analysis**: Market position, competitive landscape, and strategic initiatives
        - **Formulation Analysis**: Drug formulations, technologies, and manufacturing capabilities
        - **Pharmacokinetic Analysis**: PK/PD profiles, clinical studies, and drug interactions
        - **Clinical Trials**: Current clinical trials and development status
        - **Revenue Analysis**: Market potential and revenue data
        - **Manufacturing Information**: API and drug product manufacturers
        
        ### Key Features:
        - Real-time web search using GPT-4o Search Preview
        - Two-step validation process with LangChain enhancement
        - MongoDB storage for all reports
        - User tracking and report management
        - RESTful API design with comprehensive documentation
        
        ### Analysis Types:
        1. **comprehensive** - Full detailed analysis with all tables and interactions
        2. **basic** - Essential information only (dosage and side effects)
        3. **detailed** - Extended information with clinical data and interactions
        4. **market_analysis** - Market intelligence and competitive landscape
        5. **formulation_analysis** - Pharmaceutical formulation and technical specs
        6. **pharmacokinetic_analysis** - ADME properties and clinical implications
        """,
        version="2.0.0",
        contact={
            "name": "Cognito AI API Support",
            "email": "support@cognitoai.com",
        },
        license_info={
            "name": "MIT",
            "url": "https://opensource.org/licenses/MIT",
        },
    )
except Exception as e:
    print(f"Error initializing FastAPI app: {e}")
    raise

# CORS middleware
try:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure this for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
except Exception as e:
    print(f"Error adding CORS middleware: {e}")

# Initialize OpenAI client
openai_client = None
try:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        openai_client = OpenAI(api_key=api_key)
        if logger:
            logger.info("OpenAI client initialized successfully")
    else:
        if logger:
            logger.warning("OPENAI_API_KEY not found in environment variables")
        print("Warning: OPENAI_API_KEY not found in environment variables")
except Exception as e:
    error_msg = f"Error initializing OpenAI client: {e}"
    if logger:
        logger.error(error_msg)
    print(error_msg)

# Pydantic Models for Drug Search
class ProductSearchRequest(BaseModel):
    """Request model for drug search with user_id and product_type"""
    product_name: str = Field(..., min_length=1, max_length=100, description="Name of the drug to search for")
    product_type: str = Field(..., description="Type of search (e.g., 'comprehensive', 'basic', 'detailed', 'market_analysis', 'formulation_analysis', 'pharmacokinetic_analysis')")
    user_id: str = Field(..., min_length=1, max_length=100, description="User ID for tracking and storage")

class DrugInformation(BaseModel):
    """Structured drug information model"""
    name: str = Field(..., description="Drug name")
    generic_name: Optional[str] = Field(None, description="Generic name")
    brand_names: Optional[List[str]] = Field(None, description="Brand names")
    drug_class: Optional[str] = Field(None, description="Drug classification")
    indications: Optional[List[str]] = Field(None, description="Medical indications")
    mechanism_of_action: Optional[str] = Field(None, description="How the drug works")
    dosage: Optional[Dict[str, str]] = Field(None, description="Dosage information")
    side_effects: Optional[List[str]] = Field(None, description="Common side effects")
    contraindications: Optional[List[str]] = Field(None, description="Contraindications")
    drug_interactions: Optional[List[str]] = Field(None, description="Drug interactions")
    warnings: Optional[List[str]] = Field(None, description="Important warnings")
    formulations: Optional[List[str]] = Field(None, description="Available formulations")
    approval_status: Optional[str] = Field(None, description="FDA/regulatory approval status")
    sources: Optional[List[str]] = Field(None, description="Information sources")

# Pydantic Models for Company Search
class CompanySearchRequest(BaseModel):
    """Request model for company search"""
    company_name: str = Field(..., min_length=1, max_length=100, description="Name of the company to search for")
    user_id: Optional[str] = Field(None, min_length=1, max_length=100, description="User ID for tracking (optional)")

class CompanySearchUpdate(BaseModel):
    """Model for updating an existing company search report"""
    updates: Dict[str, Any]

# Common API Response Model
class APIResponse(BaseModel):
    """Standard API response wrapper"""
    success: bool = Field(..., description="Whether the request was successful")
    data: Optional[Any] = Field(None, description="Response data")
    message: Optional[str] = Field(None, description="Response message")
    error: Optional[str] = Field(None, description="Error message if any")
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")

# Pydantic model for updating drug search
class ProductSearchUpdateRequest(BaseModel):
    """Request model for updating drug search in MongoDB"""
    report: Optional[str] = Field(None, description="Updated report content")
    drug_name: Optional[str] = Field(None, description="Updated drug name")

############################################################################################################################
# ROOT AND HEALTH ENDPOINTS
############################################################################################################################

@app.get("/", response_model=Dict[str, str])
async def root():
    """
    API Root - Welcome endpoint
    """
    try:
        return {
            "message": "Welcome to Cognito AI Pharmaceutical Intelligence API",
            "version": "2.0.0",
            "powered_by": "GPT-4o Search Preview + LangChain",
            "features": "Drug Analysis + Company Analysis",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    except Exception as e:
        if logger:
            logger.error(f"Error in root endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/health", response_model=Dict[str, str])
async def health_check():
    """
    Health Check - Verify API and OpenAI connectivity
    """
    try:
        if not openai_client:
            return {
                "status": "warning",
                "openai_client": "not_configured",
                "message": "OpenAI API key not configured",
                "timestamp": datetime.now().isoformat()
            }
        
        # Test OpenAI connection with a simple request
        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": "Say 'API connection successful'"}],
                max_tokens=10
            )
            
            return {
                "status": "healthy",
                "openai_client": "connected",
                "model": "gpt-4o",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as openai_error:
            if logger:
                logger.error(f"OpenAI connection test failed: {openai_error}")
            return {
                "status": "error",
                "openai_client": "connection_failed",
                "error": str(openai_error),
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        if logger:
            logger.error(f"Error in health check: {e}")
        return {
            "status": "error",
            "openai_client": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.get("/info", response_model=APIResponse, tags=["Information"])
async def api_info():
    """
    Get API Information
    
    Returns information about the API, its capabilities, and usage guidelines.
    """
    try:
        return APIResponse(
            success=True,
            data={
                "api_name": "Cognito AI Pharmaceutical Intelligence API",
                "version": "2.0.0",
                "powered_by": "GPT-4o Search Preview + LangChain Validation",
                "capabilities": {
                    "drug_analysis": [
                        "Comprehensive drug information with formulations and manufacturers",
                        "Market analysis with competitive landscape and opportunities",
                        "Formulation analysis with physicochemical properties",
                        "Pharmacokinetic analysis with ADME properties and clinical implications",
                        "Two-step validation process for enhanced accuracy"
                    ],
                    "company_analysis": [
                        "Company drug portfolio analysis",
                        "Market position and competitive landscape analysis",
                        "Formulation technologies and manufacturing capabilities",
                        "Pharmacokinetic profiles and clinical studies",
                        "Clinical trials information and development status",
                        "Revenue analysis and market potential",
                        "Manufacturing information and supply chain"
                    ]
                },
                "endpoints": {
                    "drug_search": "/search/product - POST: Main drug search endpoint",
                    "drug_market_analysis": "/search/product/market-analysis - POST: Drug market analysis",
                    "drug_formulation_analysis": "/search/product/formulation-analysis - POST: Drug formulation analysis",
                    "drug_pharmacokinetic_analysis": "/search/product/pharmacokinetic-analysis - POST: Drug PK/PD analysis",
                    "company_search": "/search/company - POST: Company analysis endpoint",
                    "company_market_analysis": "/search/company/market-analysis - POST: Company market analysis",
                    "company_formulation_analysis": "/search/company/formulation-analysis - POST: Company formulation analysis",
                    "company_pharmacokinetic_analysis": "/search/company/pharmacokinetic-analysis - POST: Company PK/PD analysis",
                    "drug_reports": "/search/product/{report_id} - GET: Retrieve drug reports",
                    "company_reports": "/search/company/{report_id} - GET: Retrieve company reports",
                    "drug_user_reports": "/search/product/user/{user_id} - GET: Get user's drug reports",
                    "company_user_reports": "/search/company/user/{user_id} - GET: Get user's company reports",
                    "report_sources": "/search/sources/{report_id} - GET: Get sources used for a specific report",
                    "drug_update": "/search/product/{report_id} - PUT: Update drug report",
                    "drug_delete": "/search/product/{report_id} - DELETE: Delete drug report",
                    "company_update": "/search/company/{report_id} - PUT: Update company report",
                    "company_delete": "/search/company/{report_id} - DELETE: Delete company report",
                    "company_by_name": "/search/company/by-name/{company_name} - GET: Search by company name",
                    "company_all": "/search/company/all - GET: Get all company reports",
                    "company_stats": "/search/company/stats - GET: Get company reports statistics",
                    "health": "/health - GET: API health check",
                    "info": "/info - GET: API information"
                },
                "data_sources": [
                    "FDA, EMA, Health Canada - Regulatory data",
                    "PubMed, ClinicalTrials.gov - Clinical and research data",
                    "Company websites and financial reports - Market data",
                    "Patent databases - Intellectual property information",
                    "Drug information databases - Comprehensive drug data"
                ],
                "rate_limits": "Standard OpenAI API limits apply",
                "authentication": "OpenAI API key required"
            },
            message="API information retrieved successfully"
        )
    except Exception as e:
        if logger:
            logger.error(f"Error in api_info endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

############################################################################################################################
# DRUG SEARCH ENDPOINTS
############################################################################################################################

@app.post("/search/product", response_model=APIResponse, tags=["Drug Search"])
async def search_product(request: ProductSearchRequest):
    """
    Drug Search with User ID and Product Type
    
    This is the main drug search endpoint that accepts product_name, product_type, and user_id 
    to generate comprehensive drug information and save it to MongoDB.
    
    **Features:**
    - Real-time web search using GPT-4o Search Preview
    - User-specific search tracking and storage
    - Configurable search types (comprehensive, basic, detailed, market_analysis, formulation_analysis, pharmacokinetic_analysis)
    - Automatic MongoDB storage with user association
    
    **Example Request:**
    ```json
    {
        "product_name": "aspirin",
        "product_type": "comprehensive",
        "user_id": "user123"
    }
    ```
    
    **Product Types:**
    - `comprehensive`: Full detailed analysis with all tables and interactions
    - `basic`: Essential information only (dosage and side effects)
    - `detailed`: Extended information with clinical data and interactions
    - `market_analysis`: Comprehensive market analysis including market size, competitive landscape, regulatory status, and commercial opportunities
    - `formulation_analysis`: Detailed formulation analysis including current formulations, physicochemical properties, delivery challenges, and formulation opportunities
    - `pharmacokinetic_analysis`: Comprehensive pharmacokinetic analysis including ADME properties, drug interactions, PK/PD relationships, and clinical implications
    
    **Response includes:**
    - Drug information based on search type
    - User-specific report ID
    - Processing time and model information
    - MongoDB storage confirmation
    """
    if not openai_client:
        raise HTTPException(
            status_code=503, 
            detail="OpenAI client not configured. Please set OPENAI_API_KEY environment variable."
        )
    
    start_time = datetime.now()
    
    try:
        # Determine search options based on product_type
        if request.product_type.lower() == "comprehensive":
            include_dosage = True
            include_side_effects = True
            include_interactions = True
        elif request.product_type.lower() == "basic":
            include_dosage = True
            include_side_effects = True
            include_interactions = False
        elif request.product_type.lower() == "detailed":
            include_dosage = True
            include_side_effects = True
            include_interactions = True
        elif request.product_type.lower() == "market_analysis":
            include_dosage = False
            include_side_effects = False
            include_interactions = False
        elif request.product_type.lower() == "formulation_analysis":
            include_dosage = False
            include_side_effects = False
            include_interactions = False
        elif request.product_type.lower() == "pharmacokinetic_analysis":
            include_dosage = False
            include_side_effects = False
            include_interactions = False
        else:
            include_dosage = True
            include_side_effects = True
            include_interactions = True
        
        # Step 1: Generate initial response using GPT-4o Search Preview
        if logger:
            logger.info(f"Step 1: Generating initial response for {request.product_name} using GPT-4o Search Preview")
        
        if request.product_type.lower() == "market_analysis":
            market_prompt = create_market_analysis_prompt(request.product_name)
            
            try:
                response = openai_client.chat.completions.create(
                    model="gpt-4o-search-preview",
                    messages=[
                        {
                            "role": "system", 
                            "content": "You are a pharmaceutical market intelligence specialist. Search the web to find accurate, up-to-date market analysis information from authoritative pharmaceutical and market research sources. Provide comprehensive, well-structured market analysis with source citations."
                        },
                        {
                            "role": "user", 
                            "content": market_prompt
                        }
                    ],
                    max_tokens=2000
                )
                product_info_text = response.choices[0].message.content
                token_usage_data = None
                model_used = "gpt-4o-search-preview"
            except Exception as openai_error:
                if logger:
                    logger.error(f"OpenAI API call failed for market analysis: {openai_error}")
                raise HTTPException(
                    status_code=503,
                    detail=f"OpenAI API call failed for market analysis: {str(openai_error)}"
                )
        elif request.product_type.lower() == "formulation_analysis":
            formulation_prompt = create_formulation_analysis_prompt(request.product_name)
            
            try:
                response = openai_client.chat.completions.create(
                    model="gpt-4o-search-preview",
                    messages=[
                        {
                            "role": "system", 
                            "content": "You are a pharmaceutical formulation specialist. Search the web to find accurate, up-to-date formulation analysis information from authoritative pharmaceutical and market research sources. Provide comprehensive, well-structured formulation analysis with source citations."
                        },
                        {
                            "role": "user", 
                            "content": formulation_prompt
                        }
                    ],
                    max_tokens=2000
                )
                product_info_text = response.choices[0].message.content
                token_usage_data = None
                model_used = "gpt-4o-search-preview"
            except Exception as openai_error:
                if logger:
                    logger.error(f"OpenAI API call failed for formulation analysis: {openai_error}")
                raise HTTPException(
                    status_code=503,
                    detail=f"OpenAI API call failed for formulation analysis: {str(openai_error)}"
                )
        elif request.product_type.lower() == "pharmacokinetic_analysis":
            pharmacokinetic_prompt = create_pharmacokinetic_analysis_prompt(request.product_name)
            
            try:
                response = openai_client.chat.completions.create(
                    model="gpt-4o-search-preview",
                    messages=[
                        {
                            "role": "system", 
                            "content": "You are a pharmaceutical pharmacokinetic specialist. Search the web to find accurate, up-to-date pharmacokinetic analysis information from authoritative pharmaceutical and clinical sources. Provide comprehensive, well-structured pharmacokinetic analysis with source citations."
                        },
                        {
                            "role": "user", 
                            "content": pharmacokinetic_prompt
                        }
                    ],
                    max_tokens=2000
                )
                product_info_text = response.choices[0].message.content
                token_usage_data = None
                model_used = "gpt-4o-search-preview"
            except Exception as openai_error:
                if logger:
                    logger.error(f"OpenAI API call failed for pharmacokinetic analysis: {openai_error}")
                raise HTTPException(
                    status_code=503,
                    detail=f"OpenAI API call failed for pharmacokinetic analysis: {str(openai_error)}"
                )
        else:
            product_info_text, token_usage_data, model_used = _use_openai_search_preview(
                request.product_name, include_dosage, include_side_effects, include_interactions
            )
        
        # Step 2: Validate and enhance response using LangChain agent (if available)
        # TEMPORARILY DISABLED FOR SPECIALIZED ANALYSIS TYPES TO FIX THE COMPREHENSIVE REPORT ISSUE
        if LANGCHAIN_AVAILABLE and request.product_type.lower() not in ["market_analysis", "formulation_analysis", "pharmacokinetic_analysis"]:
            try:
                if logger:
                    logger.info(f"Step 2: Validating and enhancing response using LangChain agent for {request.product_name}")
                
                validation_result = validate_and_enhance_report_with_agent(
                    drug_name=request.product_name,
                    initial_report=product_info_text,
                    report_type=request.product_type
                )
                
                product_info_text = validation_result["enhanced_report"]
                token_usage_data = validation_result.get("token_usage", token_usage_data)
                model_used = "gpt-4o-search-preview + gpt-4o_validation"
                
                if logger:
                    logger.info(f"LangChain validation completed in {validation_result['processing_time']:.2f}s")
                    
            except Exception as validation_error:
                if logger:
                    logger.error(f"LangChain validation failed: {validation_error}")
                model_used = "gpt-4o-search-preview (validation_failed)"
                if logger:
                    logger.info("Keeping original GPT-4o Search Preview response")
        else:
            if logger:
                if request.product_type.lower() in ["market_analysis", "formulation_analysis", "pharmacokinetic_analysis"]:
                    logger.info(f"Skipping LangChain validation for {request.product_type} to preserve specialized analysis")
                else:
                    logger.info("LangChain agent not available, skipping validation step")
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Save drug search response to MongoDB with user_id
        mongo_saved = False
        report_id = None
        try:
            if is_drug_mongodb_available():
                report_id = generate_unique_report_id(request.user_id, request.product_name)
                
                product_search_data = {
                    "product_type": request.product_type,
                    "product_information": product_info_text,
                    "search_query": f"Drug search for {request.product_name} ({request.product_type})",
                    "search_options": {
                        "include_dosage": include_dosage,
                        "include_side_effects": include_side_effects,
                        "include_interactions": include_interactions
                    },
                    "token_usage": token_usage_data,
                    "timestamp": start_time.isoformat(),
                    "processing_time": processing_time,
                    "model_used": model_used
                }
                
                saved_report_id = save_drug_search(request.user_id, request.product_name, product_search_data, report_id)
                if saved_report_id:
                    if logger:
                        logger.info(f"Drug search response saved to MongoDB with report ID: {saved_report_id} for user: {request.user_id}")
                    mongo_saved = True
                else:
                    if logger:
                        logger.error("Failed to save drug search to MongoDB")
            else:
                if logger:
                    logger.warning("MongoDB not available, skipping save operation")
        except Exception as e:
            if logger:
                logger.error(f"Failed to save drug search response to MongoDB: {e}")
        
        # Return structured response
        return APIResponse(
            success=True,
            data={
                "product_name": request.product_name,
                "product_type": request.product_type,
                "user_id": request.user_id,
                "report_id": report_id,
                "search_query": f"Drug search for {request.product_name} ({request.product_type})",
                "product_information": product_info_text,
                "search_options": {
                    "include_dosage": include_dosage,
                    "include_side_effects": include_side_effects,
                    "include_interactions": include_interactions
                },
                "token_usage": token_usage_data,
                "timestamp": start_time.isoformat(),
                "mongo_saved": mongo_saved,
                "model_used": model_used,
                "agent_enhanced": LANGCHAIN_AVAILABLE
            },
            message=f"Successfully retrieved {request.product_type} information for '{request.product_name}' for user '{request.user_id}' using {model_used}",
            processing_time=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        processing_time = (datetime.now() - start_time).total_seconds()
        if logger:
            logger.error(f"Unexpected error in drug search: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to search for drug information: {str(e)}"
        )

@app.get("/search/product/{report_id}", response_model=APIResponse, tags=["Drug Search"])
async def get_product_search_report(report_id: str):
    """
    Get Drug Search Report by Report ID
    
    Retrieves a specific drug search report from MongoDB using its report ID.
    
    **Parameters:**
    - `report_id`: The unique report ID of the search to retrieve
    
    **Example:**
    `/search/product/REPORT_anonymous_LISINOPRIL_1704067200_abc123` - Get specific drug search
    """
    try:
        if not is_drug_mongodb_available():
            raise HTTPException(
                status_code=503,
                detail="MongoDB not available"
            )
        
        search_data = get_drug_search_by_report_id(report_id)
        
        if not search_data:
            raise HTTPException(
                status_code=404,
                detail=f"No drug search found with report ID '{report_id}'"
            )
        
        # Convert ObjectIds to strings for JSON serialization
        from drug_mongo_config import convert_objectids_to_strings
        search_data = convert_objectids_to_strings(search_data)
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "search_data": search_data,
                "total_count": 1
            },
            message=f"Successfully retrieved drug search with report ID '{report_id}'"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        if logger:
            logger.error(f"Failed to retrieve drug search with report ID '{report_id}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve drug search with report ID '{report_id}': {str(e)}"
        )

@app.get("/search/product/user/{user_id}", response_model=APIResponse, tags=["Drug Search"])
async def get_user_product_searches(user_id: str, limit: int = Query(50, ge=1, le=100, description="Maximum number of searches to return")):
    """
    Get All Drug Searches for a User
    
    Retrieves all drug search reports from MongoDB for a specific user.
    
    **Parameters:**
    - `user_id`: The user ID to retrieve searches for
    - `limit`: Maximum number of searches to return (default: 50, max: 100)
    
    **Example:**
    `/search/product/user/user123?limit=20` - Get up to 20 searches for user123
    """
    try:
        if not is_drug_mongodb_available():
            raise HTTPException(
                status_code=503,
                detail="MongoDB not available"
            )
        
        user_searches = get_drug_searches_by_user(user_id, limit)
        
        if not user_searches:
            return APIResponse(
                success=True,
                data={
                    "user_id": user_id,
                    "searches": [],
                    "total_count": 0
                },
                message=f"No drug searches found for user '{user_id}'"
            )
        
        # Convert ObjectIds to strings for JSON serialization
        from drug_mongo_config import convert_objectids_to_strings
        user_searches = convert_objectids_to_strings(user_searches)
        
        return APIResponse(
            success=True,
            data={
                "user_id": user_id,
                "searches": user_searches,
                "total_count": len(user_searches)
            },
            message=f"Successfully retrieved {len(user_searches)} drug searches for user '{user_id}'"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        if logger:
            logger.error(f"Failed to retrieve drug searches for user '{user_id}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve drug searches for user '{user_id}': {str(e)}"
        )

@app.put("/search/product/{report_id}", response_model=APIResponse, tags=["Drug Search"])
async def update_product_search_report(
    report_id: str,
    request: ProductSearchUpdateRequest
):
    """
    Update Drug Search Report in MongoDB
    
    Updates an existing drug search report in MongoDB using its report ID.
    Users can edit the drug information content or drug name.
    
    **Parameters:**
    - `report_id`: The unique report ID of the drug search to update (path parameter)
    
    **Request Body:**
    ```json
    {
        "report": "Updated detailed report content...",
        "drug_name": "Updated drug name"
    }
    ```
    """
    try:
        if not is_drug_mongodb_available():
            raise HTTPException(
                status_code=503,
                detail="MongoDB not available"
            )
        
        current_saved_data = get_drug_search_by_report_id(report_id)
        
        if not current_saved_data:
            raise HTTPException(
                status_code=404,
                detail=f"No drug search found with report ID '{report_id}'"
            )
        
        updated_search_data = {}
        
        if request.report is not None:
            updated_search_data["report"] = request.report
        
        if request.drug_name is not None:
            updated_search_data["drug_name"] = request.drug_name
        
        updated_search_data["updated_at"] = datetime.now().isoformat()
        
        try:
            update_success = update_drug_search(report_id, updated_search_data)
            
            if not update_success:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to update drug search in MongoDB"
                )
            
            updated_data = get_drug_search_by_report_id(report_id)
            
            # Convert ObjectIds to strings for JSON serialization
            from drug_mongo_config import convert_objectids_to_strings
            updated_data = convert_objectids_to_strings(updated_data)
            
            return APIResponse(
                success=True,
                data={
                    "report_id": report_id,
                    "updated_search_data": updated_data,
                    "message": "Drug search updated successfully"
                },
                message=f"Successfully updated drug search with report ID '{report_id}'"
            )
            
        except Exception as update_error:
            if logger:
                logger.error(f"Failed to update drug search in MongoDB: {update_error}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to update drug search in MongoDB: {str(update_error)}"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        if logger:
            logger.error(f"Failed to update drug search for report ID '{report_id}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update drug search for report ID '{report_id}': {str(e)}"
        )

@app.delete("/search/product/{report_id}", response_model=APIResponse, tags=["Drug Search"])
async def delete_product_search_report(report_id: str):
    """
    Delete Drug Search Report from MongoDB
    
    Permanently deletes a specific drug search report from MongoDB using its report ID.
    
    **Parameters:**
    - `report_id`: The unique report ID of the drug search to delete (path parameter)
    
    **Example:**
    ```
    DELETE /search/product/REPORT_anonymous_LISINOPRIL_1704067200_abc123
    # Delete specific drug search report
    ```
    """
    try:
        if not is_drug_mongodb_available():
            raise HTTPException(
                status_code=503,
                detail="MongoDB not available"
            )
        
        current_saved_data = get_drug_search_by_report_id(report_id)
        
        if not current_saved_data:
            raise HTTPException(
                status_code=404,
                detail=f"No drug search found with report ID '{report_id}'"
            )
        
        try:
            success = delete_drug_search(report_id)
            
            if not success:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to delete drug search from MongoDB"
                )
            
            return APIResponse(
                success=True,
                data={
                    "report_id": report_id,
                    "deleted_report": current_saved_data,
                    "message": "Drug search report deleted successfully"
                },
                message=f"Successfully deleted drug search with report ID '{report_id}'"
            )
            
        except Exception as delete_error:
            if logger:
                logger.error(f"Failed to delete drug search from MongoDB: {delete_error}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to delete drug search from MongoDB: {str(delete_error)}"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        if logger:
            logger.error(f"Failed to delete drug search for report ID '{report_id}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete drug search for report ID '{report_id}': {str(e)}"
        )

############################################################################################################################
# DRUG ANALYSIS ENDPOINTS
############################################################################################################################

@app.post("/search/product/market-analysis", response_model=APIResponse, tags=["Drug Search"])
async def search_drug_market_analysis(request: ProductSearchRequest):
    """
    Generates a detailed drug market analysis report using GPT-4o Search Preview.
    
    **Features:**
    - Market size and competitive landscape analysis
    - Drug portfolio market analysis
    - Pipeline and development status
    - Geographic market presence
    - Strategic initiatives and partnerships
    
    **Example Request:**
    ```json
    {
        "product_name": "Lisinopril",
        "user_id": "user123"
    }
    ```
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        market_prompt = create_market_analysis_prompt(request.product_name)
        
        response = openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a pharmaceutical market intelligence specialist. Search the web to find accurate, up-to-date market analysis information from authoritative pharmaceutical and market research sources. Provide comprehensive, well-structured market analysis with source citations."
                },
                {
                    "role": "user", 
                    "content": market_prompt
                }
            ],
            max_tokens=2000
        )
        
        product_info_text = response.choices[0].message.content
        token_usage_data = None
        model_used = "gpt-4o-search-preview"
        
        # Step 2: Validate and enhance response using LangChain agent (if available)
        if LANGCHAIN_AVAILABLE:
            try:
                if logger:
                    logger.info(f"Step 2: Validating and enhancing market analysis using LangChain agent for {request.product_name}")
                
                validation_result = validate_and_enhance_market_analysis_with_agent(
                    drug_name=request.product_name,
                    initial_report=product_info_text
                )
                
                product_info_text = validation_result["enhanced_report"]
                token_usage_data = validation_result.get("token_usage", token_usage_data)
                model_used = "gpt-4o-search-preview + LangChain Validation"
                
                if logger:
                    logger.info(f"LangChain validation completed in {validation_result['processing_time']:.2f}s")
                    
            except Exception as validation_error:
                if logger:
                    logger.error(f"LangChain validation failed: {validation_error}")
                model_used = "gpt-4o-search-preview (validation_failed)"
                if logger:
                    logger.info("Keeping original GPT-4o Search Preview response")
        else:
            if logger:
                logger.info("LangChain agent not available, skipping validation step")
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Save drug search response to MongoDB with user_id
        mongo_saved = False
        report_id = None
        try:
            if is_drug_mongodb_available():
                report_id = generate_unique_report_id(request.user_id, request.product_name)
                
                product_search_data = {
                    "product_type": "market_analysis",
                    "product_information": product_info_text,
                    "search_query": f"Market analysis for {request.product_name}",
                    "search_options": {
                        "analysis_type": "market_analysis"
                    },
                    "token_usage": token_usage_data,
                    "timestamp": start_time.isoformat(),
                    "processing_time": processing_time,
                    "model_used": model_used
                }
                
                saved_report_id = save_drug_search(request.user_id, request.product_name, product_search_data, report_id)
                if saved_report_id:
                    mongo_saved = True
                    report_id = saved_report_id
                    if logger:
                        logger.info(f"Drug market analysis saved to MongoDB with report ID: {report_id}")
                else:
                    if logger:
                        logger.error("Failed to save drug market analysis to MongoDB")
            else:
                if logger:
                    logger.warning("MongoDB not available, skipping save operation")
        except Exception as mongo_error:
            if logger:
                logger.error(f"Error saving drug market analysis to MongoDB: {mongo_error}")
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "product_information": product_info_text,
                "token_usage": token_usage_data,
                "model_used": model_used,
                "mongo_saved": mongo_saved
            },
            message=f"Drug market analysis for '{request.product_name}' generated successfully.",
            processing_time=processing_time
        )
        
    except Exception as e:
        if logger:
            logger.error(f"OpenAI API call for drug market analysis failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(e)}"
        )

@app.post("/search/product/formulation-analysis", response_model=APIResponse, tags=["Drug Search"])
async def search_drug_formulation_analysis(request: ProductSearchRequest):
    """
    Generates a detailed drug formulation analysis report using GPT-4o Search Preview.
    
    **Features:**
    - Current drug formulations portfolio
    - Formulation technologies and platforms
    - Novel formulation development
    - Manufacturing and supply chain
    - Formulation innovation and R&D
    
    **Example Request:**
    ```json
    {
        "product_name": "Lisinopril",
        "user_id": "user123"
    }
    ```
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        formulation_prompt = create_formulation_analysis_prompt(request.product_name)
        
        response = openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a pharmaceutical formulation specialist. Search the web to find accurate, up-to-date formulation analysis information from authoritative pharmaceutical and market research sources. Provide comprehensive, well-structured formulation analysis with source citations."
                },
                {
                    "role": "user", 
                    "content": formulation_prompt
                }
            ],
            max_tokens=2000
        )
        
        product_info_text = response.choices[0].message.content
        token_usage_data = None
        model_used = "gpt-4o-search-preview"
        
        # Step 2: Validate and enhance response using LangChain agent (if available)
        if LANGCHAIN_AVAILABLE:
            try:
                if logger:
                    logger.info(f"Step 2: Validating and enhancing formulation analysis using LangChain agent for {request.product_name}")
                
                validation_result = validate_and_enhance_formulation_analysis_with_agent(
                    drug_name=request.product_name,
                    initial_report=product_info_text
                )
                
                product_info_text = validation_result["enhanced_report"]
                token_usage_data = validation_result.get("token_usage", token_usage_data)
                model_used = "gpt-4o-search-preview + LangChain Validation"
                
                if logger:
                    logger.info(f"LangChain validation completed in {validation_result['processing_time']:.2f}s")
                    
            except Exception as validation_error:
                if logger:
                    logger.error(f"LangChain validation failed: {validation_error}")
                model_used = "gpt-4o-search-preview (validation_failed)"
                if logger:
                    logger.info("Keeping original GPT-4o Search Preview response")
        else:
            if logger:
                logger.info("LangChain agent not available, skipping validation step")
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Save drug search response to MongoDB with user_id
        mongo_saved = False
        report_id = None
        try:
            if is_drug_mongodb_available():
                report_id = generate_unique_report_id(request.user_id, request.product_name)
                
                product_search_data = {
                    "product_type": "formulation_analysis",
                    "product_information": product_info_text,
                    "search_query": f"Formulation analysis for {request.product_name}",
                    "search_options": {
                        "analysis_type": "formulation_analysis"
                    },
                    "token_usage": token_usage_data,
                    "timestamp": start_time.isoformat(),
                    "processing_time": processing_time,
                    "model_used": model_used
                }
                
                saved_report_id = save_drug_search(request.user_id, request.product_name, product_search_data, report_id)
                if saved_report_id:
                    mongo_saved = True
                    report_id = saved_report_id
                    if logger:
                        logger.info(f"Drug formulation analysis saved to MongoDB with report ID: {report_id}")
                else:
                    if logger:
                        logger.error("Failed to save drug formulation analysis to MongoDB")
            else:
                if logger:
                    logger.warning("MongoDB not available, skipping save operation")
        except Exception as mongo_error:
            if logger:
                logger.error(f"Error saving drug formulation analysis to MongoDB: {mongo_error}")
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "product_information": product_info_text,
                "token_usage": token_usage_data,
                "model_used": model_used,
                "mongo_saved": mongo_saved
            },
            message=f"Drug formulation analysis for '{request.product_name}' generated successfully.",
            processing_time=processing_time
        )
        
    except Exception as e:
        if logger:
            logger.error(f"OpenAI API call for drug formulation analysis failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(e)}"
        )

@app.post("/search/product/pharmacokinetic-analysis", response_model=APIResponse, tags=["Drug Search"])
async def search_drug_pharmacokinetic_analysis(request: ProductSearchRequest):
    """
    Generates a detailed drug pharmacokinetic analysis report using GPT-4o Search Preview.
    
    **Features:**
    - Drug PK/PD profiles
    - Clinical PK studies and data
    - PK/PD modeling and simulations
    - Drug-drug interactions and safety
    - PK optimization and formulation impact
    
    **Example Request:**
    ```json
    {
        "product_name": "Lisinopril",
        "user_id": "user123"
    }
    ```
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        pharmacokinetic_prompt = create_pharmacokinetic_analysis_prompt(request.product_name)
        
        response = openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a pharmaceutical pharmacokinetic specialist. Search the web to find accurate, up-to-date pharmacokinetic analysis information from authoritative pharmaceutical and clinical sources. Provide comprehensive, well-structured pharmacokinetic analysis with source citations."
                },
                {
                    "role": "user", 
                    "content": pharmacokinetic_prompt
                }
            ],
            max_tokens=2000
        )
        
        product_info_text = response.choices[0].message.content
        token_usage_data = None
        model_used = "gpt-4o-search-preview"
        
        # Step 2: Validate and enhance response using LangChain agent (if available)
        if LANGCHAIN_AVAILABLE:
            try:
                if logger:
                    logger.info(f"Step 2: Validating and enhancing pharmacokinetic analysis using LangChain agent for {request.product_name}")
                
                validation_result = validate_and_enhance_pharmacokinetic_analysis_with_agent(
                    drug_name=request.product_name,
                    initial_report=product_info_text
                )
                
                product_info_text = validation_result["enhanced_report"]
                token_usage_data = validation_result.get("token_usage", token_usage_data)
                model_used = "gpt-4o-search-preview + LangChain Validation"
                
                if logger:
                    logger.info(f"LangChain validation completed in {validation_result['processing_time']:.2f}s")
                    
            except Exception as validation_error:
                if logger:
                    logger.error(f"LangChain validation failed: {validation_error}")
                model_used = "gpt-4o-search-preview (validation_failed)"
                if logger:
                    logger.info("Keeping original GPT-4o Search Preview response")
        else:
            if logger:
                logger.info("LangChain agent not available, skipping validation step")
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Save drug search response to MongoDB with user_id
        mongo_saved = False
        report_id = None
        try:
            if is_drug_mongodb_available():
                report_id = generate_unique_report_id(request.user_id, request.product_name)
                
                product_search_data = {
                    "product_type": "pharmacokinetic_analysis",
                    "product_information": product_info_text,
                    "search_query": f"Pharmacokinetic analysis for {request.product_name}",
                    "search_options": {
                        "analysis_type": "pharmacokinetic_analysis"
                    },
                    "token_usage": token_usage_data,
                    "timestamp": start_time.isoformat(),
                    "processing_time": processing_time,
                    "model_used": model_used
                }
                
                saved_report_id = save_drug_search(request.user_id, request.product_name, product_search_data, report_id)
                if saved_report_id:
                    mongo_saved = True
                    report_id = saved_report_id
                    if logger:
                        logger.info(f"Drug pharmacokinetic analysis saved to MongoDB with report ID: {report_id}")
                else:
                    if logger:
                        logger.error("Failed to save drug pharmacokinetic analysis to MongoDB")
            else:
                if logger:
                    logger.warning("MongoDB not available, skipping save operation")
        except Exception as mongo_error:
            if logger:
                logger.error(f"Error saving drug pharmacokinetic analysis to MongoDB: {mongo_error}")
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "product_information": product_info_text,
                "token_usage": token_usage_data,
                "model_used": model_used,
                "mongo_saved": mongo_saved
            },
            message=f"Drug pharmacokinetic analysis for '{request.product_name}' generated successfully.",
            processing_time=processing_time
        )
        
    except Exception as e:
        if logger:
            logger.error(f"OpenAI API call for drug pharmacokinetic analysis failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(e)}"
        )

############################################################################################################################
# COMPANY SEARCH ENDPOINTS
############################################################################################################################

@app.post("/search/company", response_model=APIResponse, tags=["Company Search"])
async def search_company(request: CompanySearchRequest):
    """
    Generates a detailed company report using GPT-4o Search Preview.
    
    **Features:**
    - Real-time web search using GPT-4o Search Preview
    - Company drug portfolio analysis
    - Clinical trials information and development status
    - Revenue analysis and market potential
    - Manufacturing information and supply chain
    - Automatic MongoDB storage
    
    **Example Request:**
    ```json
    {
        "company_name": "Pfizer",
        "user_id": "user123"
    }
    ```
    
    **Response includes:**
    - Company drug portfolio analysis
    - Clinical trials information
    - Revenue and market potential data
    - Manufacturing and supply chain information
    - Report ID for future retrieval
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        search_prompt = create_company_search_prompt(company_name=request.company_name)
        
        response = openai_client.chat.completions.create(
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
            "source": "GPT-4o Search Preview",
            "user_id": request.user_id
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

@app.post("/search/company/market-analysis", response_model=APIResponse, tags=["Company Search"])
async def search_company_market_analysis(request: CompanySearchRequest):
    """
    Generates a detailed company market analysis report using GPT-4o Search Preview.
    
    **Features:**
    - Market position and competitive landscape analysis
    - Drug portfolio market analysis
    - Pipeline and development status
    - Geographic market presence
    - Strategic initiatives and partnerships
    
    **Example Request:**
    ```json
    {
        "company_name": "Pfizer",
        "user_id": "user123"
    }
    ```
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        search_prompt = create_company_market_analysis_prompt(company_name=request.company_name)
        
        response = openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {"role": "system", "content": "You are a specialized AI assistant that provides structured company market analysis reports based on web search results."},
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
            "source": "GPT-4o Search Preview",
            "user_id": request.user_id,
            "analysis_type": "market_analysis"
        }
        report_id = save_company_search(report_data)
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "report_content": company_info_text,
            },
            message=f"Company market analysis report for '{request.company_name}' generated successfully.",
            processing_time=(datetime.now() - start_time).total_seconds()
        )
        
    except Exception as e:
        if logger:
            logger.error(f"OpenAI API call for company market analysis failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(e)}"
        )

@app.post("/search/company/formulation-analysis", response_model=APIResponse, tags=["Company Search"])
async def search_company_formulation_analysis(request: CompanySearchRequest):
    """
    Generates a detailed company formulation analysis report using GPT-4o Search Preview.
    
    **Features:**
    - Current drug formulations portfolio
    - Formulation technologies and platforms
    - Novel formulation development
    - Manufacturing and supply chain
    - Formulation innovation and R&D
    
    **Example Request:**
    ```json
    {
        "company_name": "Pfizer",
        "user_id": "user123"
    }
    ```
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        search_prompt = create_company_formulation_analysis_prompt(company_name=request.company_name)
        
        response = openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {"role": "system", "content": "You are a specialized AI assistant that provides structured company formulation analysis reports based on web search results."},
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
            "source": "GPT-4o Search Preview",
            "user_id": request.user_id,
            "analysis_type": "formulation_analysis"
        }
        report_id = save_company_search(report_data)
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "report_content": company_info_text,
            },
            message=f"Company formulation analysis report for '{request.company_name}' generated successfully.",
            processing_time=(datetime.now() - start_time).total_seconds()
        )
        
    except Exception as e:
        if logger:
            logger.error(f"OpenAI API call for company formulation analysis failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(e)}"
        )

@app.post("/search/company/pharmacokinetic-analysis", response_model=APIResponse, tags=["Company Search"])
async def search_company_pharmacokinetic_analysis(request: CompanySearchRequest):
    """
    Generates a detailed company pharmacokinetic analysis report using GPT-4o Search Preview.
    
    **Features:**
    - Drug PK/PD profiles
    - Clinical PK studies and data
    - PK/PD modeling and simulations
    - Drug-drug interactions and safety
    - PK optimization and formulation impact
    
    **Example Request:**
    ```json
    {
        "company_name": "Pfizer",
        "user_id": "user123"
    }
    ```
    """
    if openai_client is None:
        raise HTTPException(status_code=503, detail="OpenAI client is not initialized.")
    
    start_time = datetime.now()
    
    try:
        search_prompt = create_company_pharmacokinetic_analysis_prompt(company_name=request.company_name)
        
        response = openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {"role": "system", "content": "You are a specialized AI assistant that provides structured company pharmacokinetic analysis reports based on web search results."},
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
            "source": "GPT-4o Search Preview",
            "user_id": request.user_id,
            "analysis_type": "pharmacokinetic_analysis"
        }
        report_id = save_company_search(report_data)
        
        return APIResponse(
            success=True,
            data={
                "report_id": report_id,
                "report_content": company_info_text,
            },
            message=f"Company pharmacokinetic analysis report for '{request.company_name}' generated successfully.",
            processing_time=(datetime.now() - start_time).total_seconds()
        )
        
    except Exception as e:
        if logger:
            logger.error(f"OpenAI API call for company pharmacokinetic analysis failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(e)}"
        )

@app.get("/search/company/{report_id}", response_model=APIResponse, tags=["Company Search"])
async def get_company_report(report_id: str):
    """Retrieve a previously generated company report by its ID."""
    try:
        if logger:
            logger.info(f"Attempting to retrieve company report with ID: {report_id}")
        
        report = get_company_search_by_report_id(report_id)
        
        if report is None:
            if logger:
                logger.warning(f"Company report not found for ID: {report_id}")
            raise HTTPException(status_code=404, detail="Company report not found.")
        
        if logger:
            logger.info(f"Successfully retrieved company report for ID: {report_id}")
        
        return APIResponse(
            success=True,
            data={"report": report},
            message="Company report retrieved successfully.",
            processing_time=0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company report {report_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.put("/search/company/{report_id}", response_model=APIResponse, tags=["Company Search"])
async def update_company_report(report_id: str, request: CompanySearchUpdate):
    """Update a specific company report by ID."""
    if update_company_search(report_id, request.updates) is False:
        raise HTTPException(status_code=404, detail="Company report not found or could not be updated.")
    
    return APIResponse(
        success=True,
        data={"report_id": report_id},
        message="Company report updated successfully.",
        processing_time=0
    )

@app.delete("/search/company/{report_id}", response_model=APIResponse, tags=["Company Search"])
async def delete_company_report(report_id: str):
    """Delete a company report by ID."""
    if delete_company_search(report_id) is False:
        raise HTTPException(status_code=404, detail="Company report not found or could not be deleted.")
    
    return APIResponse(
        success=True,
        data={"report_id": report_id},
        message="Company report deleted successfully.",
        processing_time=0
    )

@app.get("/search/company/by-name/{company_name}", response_model=APIResponse, tags=["Company Search"])
async def get_company_reports_by_name(company_name: str, limit: int = Query(10, ge=1, le=50)):
    """Get company reports by company name."""
    try:
        reports = get_company_searches_by_company_name(company_name, limit)
        
        return APIResponse(
            success=True,
            data={
                "company_name": company_name,
                "reports": reports,
                "total_count": len(reports)
            },
            message=f"Successfully retrieved {len(reports)} company reports for '{company_name}'",
            processing_time=0
        )
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company reports for {company_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/search/company/all", response_model=APIResponse, tags=["Company Search"])
async def get_all_company_reports_endpoint(limit: int = Query(50, ge=1, le=100), skip: int = Query(0, ge=0)):
    """Get all company reports with pagination."""
    try:
        reports = get_all_company_reports(limit, skip)
        
        return APIResponse(
            success=True,
            data={
                "reports": reports,
                "total_count": len(reports),
                "limit": limit,
                "skip": skip
            },
            message=f"Successfully retrieved {len(reports)} company reports",
            processing_time=0
        )
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving all company reports: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/search/company/user/{user_id}", response_model=APIResponse, tags=["Company Search"])
async def get_user_company_reports(user_id: str, limit: int = Query(50, ge=1, le=100)):
    """Get company reports for a specific user."""
    try:
        reports = get_company_reports_by_user_id(user_id, limit)
        
        return APIResponse(
            success=True,
            data={
                "reports": reports,
                "total_count": len(reports),
                "user_id": user_id,
                "limit": limit
            },
            message=f"Successfully retrieved {len(reports)} company reports for user: {user_id}",
            processing_time=0
        )
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company reports for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/search/company/stats", response_model=APIResponse, tags=["Company Search"])
async def get_company_reports_statistics():
    """Get statistics about company reports."""
    try:
        stats = get_company_reports_stats()
        
        return APIResponse(
            success=True,
            data=stats,
            message="Company reports statistics retrieved successfully",
            processing_time=0
        )
        
    except Exception as e:
        if logger:
            logger.error(f"Error retrieving company reports stats: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

############################################################################################################################
# SOURCES ENDPOINTS
############################################################################################################################

@app.get("/search/sources/{report_id}", response_model=APIResponse, tags=["Sources"])
async def get_report_sources(report_id: str):
    """Get sources used to generate a specific report."""
    try:
        # Try to get drug report first
        drug_report = get_drug_search_by_report_id(report_id)
        if drug_report:
            # Extract sources from drug report
            sources = extract_sources_from_report(drug_report)
            return APIResponse(
                success=True,
                data={
                    "report_id": report_id,
                    "report_type": "drug",
                    "sources": sources,
                    "report_name": drug_report.get("drug_name", "Unknown")
                },
                message=f"Successfully extracted {len(sources)} sources from drug report",
                processing_time=0
            )
        
        # Try to get company report
        company_report = get_company_search_by_report_id(report_id)
        if company_report:
            # Extract sources from company report
            sources = extract_sources_from_report(company_report)
            return APIResponse(
                success=True,
                data={
                    "report_id": report_id,
                    "report_type": "company",
                    "sources": sources,
                    "report_name": company_report.get("company_name", "Unknown")
                },
                message=f"Successfully extracted {len(sources)} sources from company report",
                processing_time=0
            )
        
        # If neither found, return error
        raise HTTPException(
            status_code=404,
            detail=f"Report not found with ID: {report_id}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        if logger:
            logger.error(f"Error getting sources for report {report_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get sources: {str(e)}"
        )

def extract_sources_from_report(report: Dict[str, Any]) -> List[Dict[str, str]]:
    """Extract sources from report content."""
    sources = []
    
    try:
        # Get the report content
        content = None
        
        # For drug reports
        if "search_data" in report:
            search_data = report["search_data"]
            if isinstance(search_data, dict):
                # Try different possible content fields
                content_fields = [
                    "product_information",
                    "report_content", 
                    "company_information",
                    "content",
                    "analysis_content",
                    "result",
                    "response",
                    "data"
                ]
                
                for field in content_fields:
                    if field in search_data and isinstance(search_data[field], str):
                        content = search_data[field]
                        break
                        
                # Check for nested structure
                if not content and "search_data" in search_data:
                    nested_data = search_data["search_data"]
                    if isinstance(nested_data, dict):
                        for field in content_fields:
                            if field in nested_data and isinstance(nested_data[field], str):
                                content = nested_data[field]
                                break
        
        # For company reports
        elif "report_content" in report:
            content = report["report_content"]
        
        if not content:
            return sources
        
        # Extract sources using enhanced regex patterns
        import re
        
        # Pattern 1: URLs in markdown format [text](url)
        markdown_url_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
        markdown_matches = re.findall(markdown_url_pattern, content)
        for text, url in markdown_matches:
            clean_url = url.strip()
            if clean_url.startswith('http'):
                sources.append({
                    "name": text.strip(),
                    "url": clean_url,
                    "type": "markdown_link",
                    "year": extract_year_from_text(text)
                })
        
        # Pattern 2: Plain URLs in text
        url_pattern = r'https?://[^\s\)\]]+'
        url_matches = re.findall(url_pattern, content)
        for url in url_matches:
            # Clean up URL
            clean_url = url.rstrip('.,;:!?')
            source_name = extract_domain_name(clean_url)
            sources.append({
                "name": source_name,
                "url": clean_url,
                "type": "url",
                "year": "Unknown"
            })
        
        # Pattern 3: [Source Name, Year] format
        pattern1 = r'\[([^\]]+),\s*(\d{4})\]'
        matches1 = re.findall(pattern1, content)
        for source_name, year in matches1:
            # Check if this source already exists with a URL
            existing_source = next((s for s in sources if s["name"] == source_name.strip()), None)
            if existing_source:
                existing_source["year"] = year
            else:
                sources.append({
                    "name": source_name.strip(),
                    "year": year,
                    "type": "citation",
                    "url": get_source_url(source_name.strip())
                })
        
        # Pattern 4: [Source Name] format
        pattern2 = r'\[([^\]]+)\]'
        matches2 = re.findall(pattern2, content)
        for source_name in matches2:
            # Skip if already found
            if not any(s["name"] == source_name.strip() for s in sources):
                sources.append({
                    "name": source_name.strip(),
                    "year": "Unknown",
                    "type": "citation",
                    "url": get_source_url(source_name.strip())
                })
        
        # Pattern 5: Look for URLs mentioned in context with source names
        # This pattern looks for URLs that appear near source names
        lines = content.split('\n')
        for i, line in enumerate(lines):
            # Look for lines that contain both a source name and a URL
            if any(source_keyword in line.lower() for source_keyword in ['fda', 'ema', 'pubmed', 'clinicaltrials', 'researchandmarkets']):
                urls_in_line = re.findall(url_pattern, line)
                for url in urls_in_line:
                    clean_url = url.rstrip('.,;:!?')
                    source_name = extract_domain_name(clean_url)
                    
                    # Check if this URL is already in our sources
                    if not any(s["url"] == clean_url for s in sources):
                        sources.append({
                            "name": source_name,
                            "url": clean_url,
                            "type": "contextual_url",
                            "year": "Unknown"
                        })
        
        # Remove duplicates based on URL (prefer URLs over citations)
        unique_sources = []
        seen_urls = set()
        seen_names = set()
        
        # First pass: add sources with URLs
        for source in sources:
            if source.get("url") and source["url"] not in seen_urls:
                unique_sources.append(source)
                seen_urls.add(source["url"])
                seen_names.add(source["name"])
        
        # Second pass: add sources without URLs (citations) if name not seen
        for source in sources:
            if not source.get("url") and source["name"] not in seen_names:
                unique_sources.append(source)
                seen_names.add(source["name"])
        
        return unique_sources
        
    except Exception as e:
        if logger:
            logger.error(f"Error extracting sources: {e}")
        return sources

def extract_year_from_text(text: str) -> str:
    """Extract year from text if present."""
    import re
    year_match = re.search(r'20[12]\d', text)
    return year_match.group() if year_match else "Unknown"

def get_source_url(source_name: str) -> str:
    """Get URL for common sources."""
    source_urls = {
        "FDA.gov": "https://www.fda.gov",
        "FDA": "https://www.fda.gov",
        "EMA.europa.eu": "https://www.ema.europa.eu",
        "EMA": "https://www.ema.europa.eu",
        "PubMed": "https://pubmed.ncbi.nlm.nih.gov",
        "PubMed (NCBI)": "https://pubmed.ncbi.nlm.nih.gov",
        "ClinicalTrials.gov": "https://clinicaltrials.gov",
        "NIH Drug Portal": "https://druginfo.nlm.nih.gov",
        "DailyMed": "https://dailymed.nlm.nih.gov",
        "RxList": "https://www.rxlist.com",
        "Drugs.com": "https://www.drugs.com",
        "Medicines.org.uk": "https://www.medicines.org.uk/emc",
        "GoodRx": "https://www.goodrx.com",
        "PharmaCircle": "https://www.pharmacircle.com",
        "researchandmarkets.com": "https://www.researchandmarkets.com",
        "Research and Markets": "https://www.researchandmarkets.com",
        "PubChem": "https://pubchem.ncbi.nlm.nih.gov",
        "DrugBank": "https://go.drugbank.com",
        "ChemSpider": "http://www.chemspider.com",
        "USPTO": "https://www.uspto.gov",
        "EPO": "https://www.epo.org",
        "WIPO": "https://www.wipo.int",
        "NCBI": "https://www.ncbi.nlm.nih.gov",
        "NIH": "https://www.nih.gov",
        "WHO": "https://www.who.int",
        "CDC": "https://www.cdc.gov",
        "NHS": "https://www.nhs.uk",
        "Health Canada": "https://www.canada.ca/en/health-canada.html",
        "TGA": "https://www.tga.gov.au",
        "PMDA": "https://www.pmda.go.jp",
        "MHRA": "https://www.gov.uk/government/organisations/medicines-and-healthcare-products-regulatory-agency",
        "ANVISA": "https://www.gov.br/anvisa",
        "CFDA": "https://www.nmpa.gov.cn",
        "KFDA": "https://www.mfds.go.kr",
        "TGA Australia": "https://www.tga.gov.au",
        "Health Canada": "https://www.canada.ca/en/health-canada.html",
        "PMDA Japan": "https://www.pmda.go.jp"
    }
    
    return source_urls.get(source_name, "")

def extract_domain_name(url: str) -> str:
    """Extract domain name from URL."""
    import re
    from urllib.parse import urlparse
    
    try:
        parsed = urlparse(url)
        domain = parsed.netloc
        # Remove www. prefix
        if domain.startswith("www."):
            domain = domain[4:]
        return domain
    except:
        # Fallback regex extraction
        match = re.search(r'https?://(?:www\.)?([^/]+)', url)
        return match.group(1) if match else url

############################################################################################################################
# HELPER FUNCTIONS
############################################################################################################################

# Helper function for OpenAI search preview (fallback)
def _use_openai_search_preview(drug_name: str, include_dosage: bool, include_side_effects: bool, include_interactions: bool):
    """Helper function to use OpenAI search preview as fallback"""
    
    # Create the search prompt
    search_prompt = create_drug_search_prompt(
        drug_name=drug_name,
        include_dosage=include_dosage,
        include_side_effects=include_side_effects,
        include_interactions=include_interactions
    )
    
    # Use GPT-4o Search Preview for real-time web search
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-search-preview",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a medical information specialist. Search the web to find accurate, up-to-date drug information from authoritative medical sources like FDA, EMA, PubMed, and medical literature. Provide comprehensive, well-structured responses with source citations."
                },
                {
                    "role": "user", 
                    "content": search_prompt
                }
            ],
            max_tokens=2000
        )
    except Exception as openai_error:
        if logger:
            logger.error(f"OpenAI API call failed: {openai_error}")
        raise HTTPException(
            status_code=503,
            detail=f"OpenAI API call failed: {str(openai_error)}"
        )
    
    try:
        product_info_text = response.choices[0].message.content
    except (IndexError, AttributeError) as e:
        if logger:
            logger.error(f"Invalid response format from OpenAI: {e}")
        raise HTTPException(
            status_code=500,
            detail="Invalid response format from OpenAI API"
        )
    
    # Return the result
    return product_info_text, None, "gpt-4o-search-preview"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 