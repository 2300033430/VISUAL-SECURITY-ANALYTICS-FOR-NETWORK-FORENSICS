# Visual Security Analytics for Network Forensics

An interactive visualization tool for security investigators to explore network connections over time, filter by protocol or IP, and quickly identify the path and scope of security incidents.

## Features

- **Graph Database Storage**: Uses Neo4j to store network flow relationships
- **Interactive Visualizations**: D3.js-powered force-directed graphs and timeline views
- **Advanced Filtering**: Filter by protocol, IP address, time range
- **Search Functionality**: Quick search for IP addresses and domains
- **Timeline Playback**: Animated playback of network activity over time
- **Performance Optimized**: Handles large-scale networks with clustering and level-of-detail rendering

## Architecture

- **Backend**: Python Flask API with Neo4j integration
- **Frontend**: HTML/CSS/JavaScript with D3.js for visualizations
- **Database**: Neo4j graph database

## Prerequisites

- Python 3.8+
- Neo4j Desktop or Neo4j Community Edition
- Node.js (optional, for serving frontend)

## Quick Start

### Automated Setup (Recommended)

```bash
# Run the setup script
python setup.py

# Follow the prompts to configure your environment
```

### Manual Setup

#### 1. Install Neo4j

Download and install Neo4j Desktop or Neo4j Community Edition from https://neo4j.com/download/

Start Neo4j and note your connection details:
- URI: `bolt://localhost:7687` (default)
- Username: `neo4j` (default)
- Password: (set during first-time setup)

#### 2. Install Python Dependencies

```bash
pip install -r backend/requirements.txt
```

Or use the setup script:
```bash
python setup.py
```

#### 3. Configure Database Connection

Copy `.env.example` to `.env` and update with your Neo4j credentials:

```bash
cp .env.example .env
# Edit .env with your Neo4j password
```

Or manually update `backend/config.py` with your Neo4j credentials.

#### 4. Initialize Database Schema

```bash
python backend/init_db.py
```

This creates the necessary constraints and indexes in Neo4j.

#### 5. Load Sample Data

```bash
python backend/load_sample_data.py
```

This will prompt you for:
- Number of flows to generate (default: 1000)
- Number of days back for timestamps (default: 7)

The script also creates a suspicious pattern (port scanning) for testing.

#### 6. Start Backend Server

```bash
python backend/app.py
```

The API will be available at `http://localhost:5000`

#### 7. Open Frontend

**Option A: Direct File Access**
- Simply open `frontend/index.html` in a modern web browser

**Option B: Local Web Server (Recommended)**
```bash
cd frontend
python -m http.server 8000
```

Then navigate to `http://localhost:8000` in your browser.

**Note:** If you use Option A, you may need to enable CORS or use a local server due to browser security restrictions.

## Usage

1. **View Network Graph**: The main view shows a force-directed graph of network connections
2. **Filter Connections**: Use the filter panel to filter by:
   - Protocol (TCP, UDP, HTTP, HTTPS, etc.)
   - Source/Destination IP
   - Time range
3. **Search**: Use the search bar to find specific IP addresses or domains
4. **Timeline Playback**: Use the timeline controls to play back network activity over time
5. **Zoom & Pan**: Click and drag to pan, scroll to zoom
6. **Node Details**: Click on any node to see detailed connection information

## API Endpoints

- `GET /api/flows` - Get all network flows (with optional filters)
- `GET /api/flows/<flow_id>` - Get specific flow details
- `GET /api/nodes` - Get all nodes (IPs/hosts)
- `GET /api/nodes/<ip>` - Get connections for specific IP
- `GET /api/timeline` - Get timeline data for playback
- `GET /api/stats` - Get network statistics

## Project Structure

```
network-forensics-viz/
├── backend/
│   ├── app.py              # Flask API server
│   ├── neo4j_client.py     # Neo4j database client
│   ├── models.py           # Data models
│   ├── init_db.py          # Database initialization
│   ├── load_sample_data.py # Sample data generator
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html          # Main HTML file
│   ├── css/
│   │   └── styles.css      # Styling
│   ├── js/
│   │   ├── app.js          # Main application logic
│   │   ├── graph.js        # D3.js graph visualization
│   │   ├── timeline.js     # Timeline visualization
│   │   └── filters.js      # Filtering logic
│   └── lib/                # External libraries (D3.js)
└── README.md
```

## Performance Considerations

- **Clustering**: Large networks are automatically clustered to reduce visual clutter
- **Level of Detail**: Graph detail adjusts based on zoom level
- **Pagination**: Large datasets are paginated for efficient loading
- **Caching**: Frequently accessed data is cached

## License

MIT
