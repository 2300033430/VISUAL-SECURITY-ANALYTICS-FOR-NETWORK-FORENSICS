# Quick Start Guide

## Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Neo4j installed and running
- [ ] Web browser (Chrome, Firefox, Edge, etc.)

## 5-Minute Setup

### Step 1: Install Dependencies
```bash
python setup.py
```

### Step 2: Configure Neo4j
1. Start Neo4j Desktop or Neo4j Community Edition
2. Create a new database (or use default)
3. Note your password
4. Update `.env` file with your password:
   ```
   NEO4J_PASSWORD=your_password_here
   ```

### Step 3: Initialize Database
```bash
python backend/init_db.py
```

### Step 4: Load Sample Data
```bash
python backend/load_sample_data.py
```
Press Enter to accept defaults (1000 flows, 7 days)

### Step 5: Start Backend
```bash
python backend/app.py
```
Keep this terminal open - the server is now running!

### Step 6: Open Frontend
Open `frontend/index.html` in your web browser, or run:
```bash
cd frontend
python -m http.server 8000
```
Then visit `http://localhost:8000`

## Troubleshooting

### "Connection refused" error
- Make sure Neo4j is running
- Check that your password in `.env` matches Neo4j
- Verify URI is `bolt://localhost:7687`

### Frontend shows "Failed to load graph data"
- Make sure backend server is running (`python backend/app.py`)
- Check browser console for CORS errors
- Try using a local web server instead of opening HTML directly

### No data visible
- Run `python backend/load_sample_data.py` to generate sample data
- Check Neo4j browser at `http://localhost:7474` to verify data exists

## Next Steps

- Explore the graph visualization
- Try filtering by protocol or IP address
- Use the timeline playback to see network activity over time
- Search for specific IP addresses
- Click nodes to see detailed connection information
