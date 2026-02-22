# Project Summary: Visual Security Analytics for Network Forensics

## Overview

This project implements a comprehensive interactive visualization tool for security investigators to explore network connections over time, filter by protocol or IP, and quickly identify the path and scope of security incidents.

## Architecture

### Backend (Python/Flask)
- **Framework**: Flask REST API
- **Database**: Neo4j graph database
- **Key Components**:
  - `neo4j_client.py`: Database client with CRUD operations
  - `app.py`: REST API endpoints
  - `load_sample_data.py`: Sample data generator with realistic network flows
  - `init_db.py`: Database schema initialization

### Frontend (HTML/CSS/JavaScript)
- **Visualization Library**: D3.js v7
- **Key Components**:
  - `graph.js`: Force-directed graph visualization
  - `timeline.js`: Timeline view with playback controls
  - `filters.js`: Filter management
  - `app.js`: Main application controller

## Features Implemented

### ✅ Core Features
1. **Graph Database Storage** - Neo4j stores network flow relationships
2. **Force-Directed Graph Visualization** - Interactive D3.js graph showing network connections
3. **Timeline View** - Time-based visualization with playback controls
4. **Advanced Filtering** - Filter by protocol, source IP, destination IP, time range
5. **Search Functionality** - Search for IP addresses and hostnames
6. **Node Details** - Click nodes to see detailed connection information

### ✅ Performance Optimizations
1. **Clustering** - Groups nodes by subnet to reduce visual clutter
2. **Level of Detail** - Graph detail adjusts based on zoom level
3. **Pagination** - Large datasets are limited and paginated
4. **Efficient Queries** - Neo4j indexes for fast lookups

### ✅ User Experience
1. **Intuitive UI** - Clean, dark-themed interface designed for analysts
2. **Interactive Controls** - Zoom, pan, drag nodes, filter, search
3. **Real-time Updates** - Graph updates when filters are applied
4. **Tooltips** - Hover over nodes/links for quick information
5. **Responsive Design** - Works on different screen sizes

## API Endpoints

- `GET /api/health` - Health check
- `GET /api/flows` - Get network flows (with filters)
- `GET /api/flows/<id>` - Get specific flow
- `GET /api/nodes` - Get all nodes
- `GET /api/nodes/<ip>` - Get connections for specific IP
- `GET /api/timeline` - Get timeline data for playback
- `GET /api/stats` - Get network statistics
- `GET /api/search` - Search for nodes
- `GET /api/graph` - Get graph data (nodes + links)

## Database Schema

### Nodes
- **Node** (label)
  - `ip` (unique, indexed)
  - `hostname`
  - `type` (host/external)
  - `last_seen`

### Relationships
- **CONNECTS_TO** - Links nodes to flows and flows to nodes
  - Pattern: `(Node)-[:CONNECTS_TO]->(Flow)-[:CONNECTS_TO]->(Node)`

### Flows
- **Flow** (label)
  - `id` (unique)
  - `protocol` (indexed)
  - `port`
  - `timestamp` (indexed)
  - `bytes_sent`
  - `bytes_received`
  - `flags`

## File Structure

```
network-forensics-viz/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── neo4j_client.py        # Neo4j database client
│   ├── config.py              # Configuration
│   ├── init_db.py             # Database initialization
│   ├── load_sample_data.py    # Sample data generator
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── index.html             # Main HTML file
│   ├── css/
│   │   └── styles.css         # Styling
│   └── js/
│       ├── app.js             # Main application
│       ├── graph.js           # Graph visualization
│       ├── timeline.js        # Timeline visualization
│       └── filters.js         # Filter management
├── setup.py                   # Setup script
├── README.md                  # Full documentation
├── QUICKSTART.md             # Quick start guide
└── .env.example              # Environment template
```

## Technologies Used

- **Backend**: Python 3.8+, Flask, Neo4j
- **Frontend**: HTML5, CSS3, JavaScript (ES6+), D3.js v7
- **Database**: Neo4j Graph Database
- **API**: RESTful API with JSON responses

## Key Design Decisions

1. **Graph Database**: Chose Neo4j for efficient relationship queries and natural representation of network connections
2. **D3.js**: Selected for powerful, flexible graph visualizations
3. **Force-Directed Layout**: Provides intuitive spatial organization of network nodes
4. **Modular Architecture**: Separated concerns (graph, timeline, filters) for maintainability
5. **Dark Theme**: Designed for extended use by security analysts

## Performance Considerations

- **Clustering**: Reduces "hairball" problem for large networks
- **Indexing**: Neo4j indexes on IP, timestamp, and protocol for fast queries
- **Limit Queries**: Default limit of 500-1000 nodes/links prevents browser overload
- **Efficient Rendering**: D3.js uses SVG for scalable, performant graphics
- **Caching**: Browser caching of static assets

## Future Enhancements

Potential improvements:
- Export functionality (PNG, SVG, CSV)
- Advanced analytics (anomaly detection, pattern recognition)
- Real-time data streaming
- Multiple graph layout algorithms
- Custom color schemes
- Saved filter presets
- Collaboration features
- Integration with SIEM systems

## Testing

To test the application:
1. Load sample data (includes suspicious patterns)
2. Use filters to isolate specific protocols or IPs
3. Use timeline playback to see activity over time
4. Search for specific IPs to trace connections
5. Click nodes to see detailed connection information

## License

MIT License - See LICENSE file (if added)
