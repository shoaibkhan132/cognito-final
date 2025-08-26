# Company Reports MongoDB Setup

This document describes the MongoDB setup for storing and managing company search reports in the PharmacyGenius application.

## Overview

The company reports system provides comprehensive storage and retrieval functionality for pharmaceutical company search reports generated using GPT-4o Search Preview. The system is built on MongoDB and includes:

- **Database Storage**: Secure storage of company search reports with unique IDs
- **Search & Retrieval**: Multiple ways to find and retrieve reports
- **CRUD Operations**: Create, Read, Update, Delete functionality
- **Statistics**: Collection statistics and analytics
- **Indexing**: Optimized database performance with proper indexes

## Database Structure

### Collection: `company_reports`

Each document in the `company_reports` collection has the following structure:

```json
{
  "_id": "COMPANY_REPORT_PFIZER_1703123456_a1b2c3d4",
  "company_name": "Pfizer Inc.",
  "report_content": "Markdown formatted report content...",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "source": "GPT-4o Search Preview",
  "user_id": "user123",
  "search_parameters": {
    "include_clinical_trials": true,
    "market_research": true
  },
  "status": "completed",
  "version": "1.0"
}
```

### Indexes

The following indexes are created for optimal performance:

- `company_name` - For searching by company name
- `created_at` - For date-based queries and sorting
- `user_id` - For user-specific queries
- `company_name + created_at` - Compound index for efficient filtering

## Environment Variables

Make sure your `.env` file contains the following variables:

```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB_NAME=pharmacygenius
```

## Files

### 1. `setup.py`
Main MongoDB operations module containing:
- Database connection management
- CRUD operations for company reports
- Search and retrieval functions
- Statistics and analytics
- Index management

### 2. `company_report.py`
FastAPI application with endpoints:
- `POST /search/company` - Create new company report
- `GET /search/company/{report_id}` - Get specific report
- `PUT /search/company/{report_id}` - Update report
- `DELETE /search/company/{report_id}` - Delete report
- `GET /search/company/by-name/{company_name}` - Search by company name
- `GET /search/company/all` - Get all reports with pagination
- `GET /search/company/stats` - Get collection statistics
- `POST /search/company/setup` - Setup collection indexes

### 3. `test_setup.py`
Comprehensive test script to verify:
- MongoDB connection
- Database operations
- API functionality
- Environment variables

## Usage

### 1. Setup and Testing

Run the test script to verify your setup:

```bash
python test_setup.py
```

This will:
- Check environment variables
- Test MongoDB connection
- Create indexes
- Perform CRUD operations
- Clean up test data

### 2. Starting the API

Start the company reports API:

```bash
python company_report.py
```

The API will be available at `http://localhost:8001`

### 3. API Examples

#### Create a Company Report

```bash
curl -X POST "http://localhost:8001/search/company" \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Pfizer Inc."
  }'
```

#### Get a Specific Report

```bash
curl -X GET "http://localhost:8001/search/company/COMPANY_REPORT_PFIZER_1703123456_a1b2c3d4"
```

#### Search by Company Name

```bash
curl -X GET "http://localhost:8001/search/company/by-name/Pfizer?limit=10"
```

#### Get All Reports

```bash
curl -X GET "http://localhost:8001/search/company/all?limit=50&skip=0"
```

#### Get Statistics

```bash
curl -X GET "http://localhost:8001/search/company/stats"
```

## Database Functions

### Core Functions

- `save_company_search(data)` - Save a new company report
- `get_company_search_by_report_id(report_id)` - Get report by ID
- `update_company_search(report_id, updates)` - Update existing report
- `delete_company_search(report_id)` - Delete a report

### Search Functions

- `get_company_searches_by_company_name(company_name, limit)` - Search by company name
- `get_all_company_reports(limit, skip)` - Get all reports with pagination
- `get_company_reports_by_date_range(start_date, end_date)` - Get reports by date range

### Utility Functions

- `get_company_reports_stats()` - Get collection statistics
- `create_company_reports_indexes()` - Create database indexes
- `generate_unique_company_report_id(company_name)` - Generate unique report IDs

## Report ID Format

Report IDs follow this format:
```
COMPANY_REPORT_{COMPANY_NAME}_{TIMESTAMP}_{UUID}
```

Example:
```
COMPANY_REPORT_PFIZER_INC_1703123456_a1b2c3d4
```

## Error Handling

The system includes comprehensive error handling for:
- MongoDB connection failures
- Duplicate key errors
- Invalid data formats
- Missing environment variables
- Network timeouts

## Performance Considerations

- **Indexes**: Proper indexes are created for common query patterns
- **Connection Pooling**: MongoDB client uses connection pooling
- **Timeout Handling**: 5-second timeout for server selection
- **Pagination**: Large result sets are paginated
- **Case-Insensitive Search**: Company name searches are case-insensitive

## Monitoring

The system includes logging for:
- Database operations
- Error conditions
- Performance metrics
- User actions

Logs are written to the console and can be configured for file output.

## Security

- Environment variables for sensitive configuration
- Input validation on all API endpoints
- No sensitive data in logs
- Proper error handling without information leakage

## Troubleshooting

### Common Issues

1. **Connection Failed**: Check `MONGODB_URI` in `.env`
2. **Database Not Found**: Verify `MONGODB_DB_NAME` is correct
3. **Permission Denied**: Ensure MongoDB user has proper permissions
4. **Index Creation Failed**: Check MongoDB user has index creation privileges

### Debug Mode

Enable debug logging by setting the log level:

```python
logging.basicConfig(level=logging.DEBUG)
```

## Integration with Existing System

The company reports system integrates seamlessly with the existing PharmacyGenius application:

- Uses the same MongoDB database (`pharmacygenius`)
- Follows the same coding patterns as `mongo_config.py`
- Compatible with existing authentication and authorization
- Extends the API without breaking existing functionality

## Future Enhancements

Potential improvements:
- Full-text search capabilities
- Report versioning
- Export functionality (PDF, Excel)
- Advanced analytics and reporting
- Real-time notifications
- Bulk operations
- Data archival and cleanup
