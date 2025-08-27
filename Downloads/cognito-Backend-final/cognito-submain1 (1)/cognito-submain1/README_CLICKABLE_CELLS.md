# Clickable Table Cells Feature

## Overview

The application now supports clickable table cells that allow users to view the data sources and links used to generate the information in each cell. This feature provides transparency and traceability for all data displayed in the analysis tables.

## Features

### 🔗 Clickable Cells
- **Interactive Table Cells**: All cells in analysis tables are now clickable
- **Visual Indicators**: Hover effects and link icons indicate clickable cells
- **Tooltips**: Helpful tooltips show "Click to view data sources" on hover

### 📊 Sources Popup
- **Comprehensive Source Display**: Shows all sources used for the selected data
- **Source Types**: Displays different types of sources (URLs, citations, markdown links)
- **Direct Links**: Click to open source URLs in new tabs
- **Source Metadata**: Shows source names, years, and types
- **Copy Functionality**: Copy all source URLs to clipboard

### 🎨 Visual Enhancements
- **Hover Effects**: Cells highlight with colored borders on hover
- **Link Icons**: Small link icons appear in each cell
- **Info Alerts**: Informational alerts above tables explain the feature
- **Responsive Design**: Works on all screen sizes

## How It Works

### Frontend Implementation
1. **Cell Click Handler**: Each table cell has an `onClick` handler
2. **Report ID Retrieval**: Uses the current report ID to fetch sources
3. **Sources API Call**: Calls the backend `/search/sources/{report_id}` endpoint
4. **Popup Display**: Shows sources in a modal dialog

### Backend Implementation
1. **Source Extraction**: Parses report content for URLs and citations
2. **Multiple Patterns**: Uses regex patterns to find different source types
3. **Source Mapping**: Maps common source names to their URLs
4. **Structured Response**: Returns sources in a structured format

## Source Types Supported

### 1. Markdown Links
- Format: `[Source Name](URL)`
- Example: `[FDA.gov](https://www.fda.gov)`

### 2. Plain URLs
- Format: Direct URLs in text
- Example: `https://www.fda.gov/drugs`

### 3. Citations
- Format: `[Source Name, Year]`
- Example: `[FDA.gov, 2024]`

### 4. Contextual URLs
- URLs found near source keywords
- Example: URLs near "FDA", "EMA", "PubMed"

## Usage

### For Users
1. **Search for Data**: Perform a drug or company search
2. **View Results**: Tables will display with clickable cells
3. **Click Any Cell**: Click on any cell to view its sources
4. **Explore Sources**: Browse through the list of sources
5. **Open Links**: Click on source URLs to open them
6. **Copy URLs**: Use "Copy All URLs" to copy all sources

### For Developers
1. **Import Component**: Import `SourcesPopup` component
2. **Add State**: Add sources popup state to your component
3. **Handle Clicks**: Implement cell click handlers
4. **Fetch Sources**: Use the sources API to get source data
5. **Display Popup**: Show the sources popup with the data

## API Endpoints

### Get Sources for Report
```
GET /search/sources/{report_id}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "report_id": "REPORT_123",
    "report_type": "drug",
    "sources": [
      {
        "name": "FDA.gov",
        "url": "https://www.fda.gov",
        "type": "url",
        "year": "2024"
      }
    ]
  }
}
```

## Components

### SourcesPopup
- **Location**: `src/components/SourcesPopup.js`
- **Props**:
  - `open`: Boolean to control popup visibility
  - `onClose`: Function to close the popup
  - `reportId`: ID of the report to fetch sources for
  - `cellData`: The cell data that was clicked
  - `reportType`: Type of report ("drug" or "company")

### Modified Pages
- **DrugSearch.js**: Added clickable cells for drug analysis tables
- **CompanySearch.js**: Added clickable cells for company analysis tables

## Styling

### Cell Hover Effects
- **Drug Search**: Blue hover effects (`#2563eb`)
- **Company Search**: Purple hover effects (`#7c3aed`)
- **Border Animation**: Animated border appears on hover
- **Background Change**: Subtle background color change

### Popup Styling
- **Gradient Header**: Blue gradient header with source icon
- **Responsive Layout**: Adapts to different screen sizes
- **Scrollable Content**: Handles long lists of sources
- **Modern Design**: Clean, modern Material-UI design

## Error Handling

### Frontend
- **No Report ID**: Shows warning if report ID is not available
- **API Errors**: Displays error messages in the popup
- **No Sources**: Shows informational message when no sources found

### Backend
- **Report Not Found**: Returns 404 if report doesn't exist
- **Invalid Report ID**: Handles malformed report IDs
- **Extraction Errors**: Gracefully handles parsing errors

## Future Enhancements

### Planned Features
1. **Source Filtering**: Filter sources by type or year
2. **Source Search**: Search within sources
3. **Source Categories**: Group sources by category
4. **Source Validation**: Validate source URLs
5. **Source Analytics**: Track most used sources

### Potential Improvements
1. **Caching**: Cache source data for better performance
2. **Batch Loading**: Load sources for multiple cells at once
3. **Source Scoring**: Rank sources by reliability
4. **User Feedback**: Allow users to rate source quality

## Technical Notes

### Performance Considerations
- Sources are fetched on-demand when cells are clicked
- No pre-loading to avoid unnecessary API calls
- Popup state is managed locally in each component

### Security Considerations
- URLs are opened in new tabs with `noopener,noreferrer`
- Source URLs are validated before display
- No sensitive data is exposed in source extraction

### Browser Compatibility
- Works in all modern browsers
- Uses standard clipboard API for copying
- Responsive design works on mobile devices

## Troubleshooting

### Common Issues
1. **Sources Not Loading**: Check if report ID is valid
2. **No Sources Found**: Report may not contain extractable sources
3. **API Errors**: Verify backend is running and accessible
4. **Click Not Working**: Ensure JavaScript is enabled

### Debug Steps
1. Check browser console for errors
2. Verify API endpoint is responding
3. Check report ID format
4. Test with different reports

## Contributing

To add clickable cells to new components:

1. Import the `SourcesPopup` component
2. Add sources popup state
3. Implement cell click handlers
4. Add visual indicators to cells
5. Test with various data types

## Support

For issues or questions about the clickable cells feature:
- Check the browser console for errors
- Verify the backend sources endpoint is working
- Test with different report types
- Review the API documentation
