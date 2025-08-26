# Product Search API with LangChain Agent

This document describes the enhanced product search functionality that uses a **LangChain agent** to generate comprehensive product information and save it to MongoDB. The API now features advanced AI capabilities with web search tools for the best possible reports.

## Overview

The enhanced product search functionality allows users to:
- **Advanced AI Agent**: Use LangChain agent with web search tools for comprehensive reports
- **Real-time Web Search**: Get current information from authoritative medical sources
- **Structured Reports**: Receive well-organized information with source citations
- **Multiple Report Types**: Choose from basic, detailed, or comprehensive reports
- **User Tracking**: Associate searches with specific user IDs
- **Automatic Storage**: Save all search results to MongoDB with enhanced metadata
- **Intelligent Fallback**: Automatic fallback to OpenAI search preview if needed
- **Enhanced Quality**: Better structured information with web search capabilities

## Main Search Endpoint

### Product Search
**POST** `/search/product`

Search for product information with user tracking and configurable search types.

**Request Body:**
```json
{
    "product_name": "aspirin",
    "product_type": "comprehensive",
    "user_id": "user123"
}
```

**Parameters:**
- `product_name` (string, required): Name of the product to search for
- `product_type` (string, required): Type of search ("comprehensive", "basic", "detailed")
- `user_id` (string, required): User ID for tracking and storage

**Product Types:**
- `comprehensive`: Full detailed analysis with all tables and interactions (LangChain agent enhanced)
- `basic`: Essential information only (dosage and side effects) (LangChain agent enhanced)
- `detailed`: Extended information with clinical data and interactions (LangChain agent enhanced)

**LangChain Agent Features:**
- **Web Search Tools**: Real-time search across medical databases
- **Source Citations**: All information includes authoritative sources
- **Structured Reports**: Well-organized information with clear sections
- **Current Data**: Always up-to-date information from the web
- **Enhanced Quality**: Better comprehensive reports than standard search

**Response:**
```json
{
    "success": true,
    "data": {
        "product_name": "aspirin",
        "product_type": "comprehensive",
        "user_id": "user123",
        "report_id": "REPORT_user123_ASPIRIN_1704067200_abc123",
        "product_information": "...",
        "search_options": {
            "include_dosage": true,
            "include_side_effects": true,
            "include_interactions": true
        },
        "timestamp": "2024-01-01T12:00:00",
        "mongo_saved": true
    },
    "message": "Successfully retrieved comprehensive information for 'aspirin' for user 'user123'",
    "processing_time": 15.23
}
```

## Additional Endpoints

### Get User Searches
**GET** `/search/product/user/{user_id}`

Retrieve all product searches for a specific user.

**Parameters:**
- `user_id` (path parameter): The user ID to retrieve searches for
- `limit` (query parameter, optional): Maximum number of searches to return (default: 50, max: 100)

**Example:**
```
GET /search/product/user/user123?limit=20
```

**Response:**
```json
{
    "success": true,
    "data": {
        "user_id": "user123",
        "searches": [
            {
                "user_id": "user123",
                "drug_name": "aspirin",
                "report_id": "REPORT_user123_ASPIRIN_1704067200_abc123",
                "search_data": {
                    "product_name": "aspirin",
                    "product_type": "comprehensive",
                    "product_information": "...",
                    "timestamp": "2024-01-01T12:00:00"
                },
                "created_at": "2024-01-01T12:00:00"
            }
        ],
        "total_count": 1
    },
    "message": "Successfully retrieved 1 product searches for user 'user123'"
}
```

### Get Specific Report
**GET** `/search/product/{report_id}`

Retrieve a specific product search report by its report ID.

### Update Report
**PUT** `/search/product/{report_id}`

Update an existing product search report.

### Delete Report
**DELETE** `/search/product/{report_id}`

Delete a specific product search report.

## MongoDB Storage

All product searches are automatically saved to MongoDB with a clean, structured format:

```json
{
    "report_id": "REPORT_user123_ASPIRIN_1704067200_abc123",
    "user_id": "user123",
    "drug_name": "aspirin",
    "product_type": "comprehensive",
    "report": "Generated report content with tables and information...",
    "search_query": "Search prompt used for the query...",
    "search_options": {
        "include_dosage": true,
        "include_side_effects": true,
        "include_interactions": true
    },
    "processing_time": 15.23,
    "model_used": "gpt-4o-search-preview",
    "token_usage": null,
    "created_at": "2024-01-01T12:00:00.000Z",
    "updated_at": "2024-01-01T12:00:00.000Z",
    "timestamp": "2024-01-01T12:00:00"
}
```

### MongoDB Document Fields:

- **`report_id`**: Unique identifier for each search report
- **`user_id`**: User who performed the search
- **`drug_name`**: Name of the searched product/drug
- **`product_type`**: Type of search (comprehensive, basic, detailed)
- **`report`**: The actual generated report content
- **`search_query`**: The search prompt used for the query
- **`search_options`**: Configuration options for the search
- **`processing_time`**: Time taken to generate the report (seconds)
- **`model_used`**: AI model used for generation
- **`token_usage`**: Token usage information (if available)
- **`created_at`**: When the record was created in MongoDB
- **`updated_at`**: When the record was last updated
- **`timestamp`**: Original search timestamp

## Usage Examples

### Python Example

```python
import requests

# Product search
search_data = {
    "product_name": "aspirin",
    "product_type": "comprehensive",
    "user_id": "user123"
}

response = requests.post(
    "http://localhost:8000/search/product",
    json=search_data
)

if response.status_code == 200:
    result = response.json()
    print(f"Search completed for {result['data']['product_name']}")
    print(f"Report ID: {result['data']['report_id']}")
    print(f"Saved to MongoDB: {result['data']['mongo_saved']}")

# Get user searches
user_searches = requests.get(
    "http://localhost:8000/search/product/user/user123",
    params={"limit": 10}
)

if user_searches.status_code == 200:
    searches = user_searches.json()
    print(f"Found {searches['data']['total_count']} searches for user")
```

### cURL Example

```bash
# Product search
curl -X POST "http://localhost:8000/search/product" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "aspirin",
    "product_type": "comprehensive",
    "user_id": "user123"
  }'

# Get user searches
curl -X GET "http://localhost:8000/search/product/user/user123?limit=10"
```

## Testing

Use the provided test script to verify the functionality:

```bash
python test_product_search.py
```

The test script will:
1. Test health check endpoint
2. Test API info endpoint
3. Perform multiple product searches with different types
4. Retrieve user search history
5. Display results and MongoDB storage status

## Error Handling

The API includes comprehensive error handling:

- **503 Service Unavailable**: OpenAI client not configured or MongoDB not available
- **404 Not Found**: No searches found for user or report ID
- **500 Internal Server Error**: Unexpected errors during processing
- **Timeout**: Requests timeout after 2 minutes for search operations

## Configuration

Make sure to set the following environment variables:

```bash
OPENAI_API_KEY=your_openai_api_key
MONGODB_URI=your_mongodb_connection_string
MONGODB_DB_NAME=cognitoai
```

## LangChain Agent

### What is the LangChain Agent?

The LangChain agent is an advanced AI system that enhances the drug search functionality by:

- **Web Search Integration**: Uses DuckDuckGo search to find current information
- **Intelligent Processing**: Combines multiple sources for comprehensive reports
- **Source Citations**: Provides authoritative references for all information
- **Structured Output**: Organizes information in clear, readable formats
- **Real-time Data**: Always provides the most current information available

### Agent Capabilities

- **Medical Database Search**: Searches FDA, EMA, PubMed, and medical literature
- **Comprehensive Analysis**: Combines multiple sources for complete information
- **Quality Assurance**: Ensures information accuracy and completeness
- **Fallback System**: Automatically falls back to OpenAI search if needed
- **Enhanced Metadata**: Provides detailed information about sources and processing

### Agent vs Standard Search

| Feature | LangChain Agent | Standard Search |
|---------|----------------|-----------------|
| Web Search | ✅ Real-time web search | ❌ Limited to training data |
| Source Citations | ✅ Always included | ❌ Not available |
| Current Information | ✅ Always up-to-date | ❌ May be outdated |
| Structured Reports | ✅ Well-organized sections | ⚠️ Basic formatting |
| Multiple Sources | ✅ Combines multiple sources | ❌ Single source |
| Quality | ✅ Enhanced quality | ⚠️ Standard quality |

## Benefits

1. **Advanced AI Agent**: LangChain agent provides enhanced report generation
2. **Real-time Web Search**: Get current information from authoritative sources
3. **Source Citations**: All information includes proper references
4. **Enhanced Quality**: Better structured and more comprehensive reports
5. **User Tracking**: Associate searches with specific users
6. **Search History**: Retrieve and manage user search history
7. **Configurable Search Types**: Choose the level of detail needed
8. **Automatic Storage**: All searches automatically saved to MongoDB
9. **Unique Report IDs**: Each search gets a unique identifier for retrieval
10. **Performance Tracking**: Monitor processing times and API usage
11. **Intelligent Fallback**: Automatic fallback to OpenAI search if needed

## API Summary

**Available Endpoints:**
- `POST /search/product` - Main product search endpoint
- `GET /search/product/user/{user_id}` - Get user search history
- `GET /search/product/{report_id}` - Get specific report
- `PUT /search/product/{report_id}` - Update report
- `DELETE /search/product/{report_id}` - Delete report
- `GET /health` - Health check
- `GET /info` - API information

**Key Features:**
- Single, unified search endpoint
- User-specific search tracking
- Configurable search types
- Automatic MongoDB storage
- Complete CRUD operations for reports
