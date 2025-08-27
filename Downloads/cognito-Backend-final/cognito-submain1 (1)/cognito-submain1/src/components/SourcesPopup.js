import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  Box,
  Chip,
  Link,
  CircularProgress,
  Alert,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  IconButton,
  Tooltip
} from '@mui/material';
import {
  OpenInNew,
  Link as LinkIcon,
  CalendarToday,
  Source,
  Close,
  Launch
} from '@mui/icons-material';
import { sourcesAPI } from '../services/api';

const SourcesPopup = ({ open, onClose, reportId, cellData, reportType = 'drug' }) => {
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (open && reportId) {
      fetchSources();
    }
  }, [open, reportId]);

  const fetchSources = async () => {
    if (!reportId) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const response = await sourcesAPI.getSources(reportId);
      console.log('Sources response:', response);
      
      if (response.data && response.data.success) {
        setSources(response.data.data.sources || []);
      } else {
        setError('Failed to fetch sources');
      }
    } catch (err) {
      console.error('Error fetching sources:', err);
      setError(err.userMessage || 'Failed to fetch sources');
    } finally {
      setLoading(false);
    }
  };

  const handleSourceClick = (url) => {
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer');
    }
  };

  const getSourceIcon = (sourceType) => {
    switch (sourceType) {
      case 'markdown_link':
      case 'url':
      case 'contextual_url':
        return <LinkIcon color="primary" />;
      case 'citation':
        return <Source color="secondary" />;
      default:
        return <Source />;
    }
  };

  const formatSourceName = (name) => {
    // Clean up source names
    return name
      .replace(/\[|\]/g, '') // Remove brackets
      .replace(/,\s*\d{4}$/, '') // Remove year suffix
      .trim();
  };

  const getSourceYear = (source) => {
    if (source.year && source.year !== 'Unknown') {
      return source.year;
    }
    
    // Try to extract year from name
    const yearMatch = source.name.match(/\b(20[12]\d)\b/);
    return yearMatch ? yearMatch[1] : null;
  };

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="md"
      fullWidth
      PaperProps={{
        sx: {
          borderRadius: 2,
          maxHeight: '80vh'
        }
      }}
    >
      <DialogTitle sx={{ 
        pb: 1,
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
        color: 'white'
      }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <Source />
          <Typography variant="h6" sx={{ fontWeight: 600 }}>
            Data Sources
          </Typography>
        </Box>
        <IconButton
          onClick={onClose}
          sx={{ color: 'white' }}
          size="small"
        >
          <Close />
        </IconButton>
      </DialogTitle>

      <DialogContent sx={{ pt: 2 }}>
        {cellData && (
          <Box sx={{ mb: 3, p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Selected Cell Data:
            </Typography>
            <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
              {cellData}
            </Typography>
          </Box>
        )}

        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
            <CircularProgress />
          </Box>
        )}

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {!loading && !error && sources.length === 0 && (
          <Alert severity="info" sx={{ mb: 2 }}>
            No sources found for this data. The information may have been generated from general knowledge or multiple sources.
          </Alert>
        )}

        {!loading && !error && sources.length > 0 && (
          <Box>
            <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600 }}>
              {sources.length} source{sources.length !== 1 ? 's' : ''} found:
            </Typography>
            
            <List sx={{ p: 0 }}>
              {sources.map((source, index) => (
                <React.Fragment key={index}>
                  <ListItem 
                    sx={{ 
                      px: 0,
                      py: 1,
                      '&:hover': { bgcolor: 'grey.50' },
                      borderRadius: 1
                    }}
                  >
                    <ListItemIcon sx={{ minWidth: 40 }}>
                      {getSourceIcon(source.type)}
                    </ListItemIcon>
                    
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
                          <Typography variant="body2" sx={{ fontWeight: 500 }}>
                            {formatSourceName(source.name)}
                          </Typography>
                          
                          {getSourceYear(source) && (
                            <Chip
                              icon={<CalendarToday />}
                              label={getSourceYear(source)}
                              size="small"
                              variant="outlined"
                              sx={{ height: 20, fontSize: '0.75rem' }}
                            />
                          )}
                          
                          <Chip
                            label={source.type.replace('_', ' ')}
                            size="small"
                            variant="outlined"
                            sx={{ height: 20, fontSize: '0.75rem' }}
                          />
                        </Box>
                      }
                      
                      secondary={
                        source.url ? (
                          <Link
                            href={source.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            sx={{ 
                              display: 'flex', 
                              alignItems: 'center', 
                              gap: 0.5,
                              textDecoration: 'none',
                              '&:hover': { textDecoration: 'underline' }
                            }}
                            onClick={(e) => {
                              e.preventDefault();
                              handleSourceClick(source.url);
                            }}
                          >
                            <OpenInNew sx={{ fontSize: 16 }} />
                            {source.url}
                          </Link>
                        ) : (
                          <Typography variant="body2" color="text.secondary">
                            No direct link available
                          </Typography>
                        )
                      }
                    />
                    
                    {source.url && (
                      <Tooltip title="Open source">
                        <IconButton
                          size="small"
                          onClick={() => handleSourceClick(source.url)}
                          sx={{ ml: 1 }}
                        >
                          <Launch />
                        </IconButton>
                      </Tooltip>
                    )}
                  </ListItem>
                  
                  {index < sources.length - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </Box>
        )}
      </DialogContent>

      <DialogActions sx={{ p: 2, pt: 1 }}>
        <Button onClick={onClose} variant="outlined">
          Close
        </Button>
        {sources.length > 0 && (
          <Button
            onClick={() => {
              // Copy all source URLs to clipboard
              const urls = sources
                .filter(s => s.url)
                .map(s => `${s.name}: ${s.url}`)
                .join('\n');
              navigator.clipboard.writeText(urls);
            }}
            variant="contained"
            startIcon={<LinkIcon />}
          >
            Copy All URLs
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );
};

export default SourcesPopup;
