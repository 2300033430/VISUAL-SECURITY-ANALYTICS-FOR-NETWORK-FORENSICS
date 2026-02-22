"""
Flask API server for Network Forensics Visualization.
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
from neo4j_client import Neo4jClient
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, API_PREFIX
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Initialize Neo4j client
neo4j_client = Neo4jClient(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)


def parse_datetime(param):
    """Safely parse datetime from request parameter."""
    if param:
        try:
            return datetime.fromisoformat(param)
        except ValueError:
            return None
    return None


def validate_limit(limit_param, default=1000, max_limit=10000):
    """Validate and parse limit parameter."""
    try:
        limit = int(limit_param)
        if limit < 1:
            return default
        return min(limit, max_limit)
    except (ValueError, TypeError):
        return default


@app.route(f"{API_PREFIX}/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "network-forensics-api"})


@app.route(f"{API_PREFIX}/flows", methods=["GET"])
def get_flows():
    """Get network flows with optional filters."""
    try:
        protocol = request.args.get("protocol")
        source_ip = request.args.get("source_ip")
        dest_ip = request.args.get("dest_ip")
        start_time = parse_datetime(request.args.get("start_time"))
        end_time = parse_datetime(request.args.get("end_time"))
        limit = validate_limit(request.args.get("limit", 1000))
        
        flows = neo4j_client.get_all_flows(
            protocol=protocol,
            source_ip=source_ip,
            dest_ip=dest_ip,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        # Convert datetime objects to ISO format strings
        for flow in flows:
            if flow.get("timestamp"):
                flow["timestamp"] = flow["timestamp"].isoformat()
        
        return jsonify({"flows": flows, "count": len(flows)})
    
    except Exception as e:
        logger.error(f"Error getting flows: {e}")
        return jsonify({"error": str(e)}), 500


@app.route(f"{API_PREFIX}/flows/<flow_id>", methods=["GET"])
def get_flow(flow_id):
    """Get specific flow details."""
    try:
        flow = neo4j_client.get_flow_by_id(flow_id)
        
        if flow:
            if flow.get("timestamp"):
                flow["timestamp"] = flow["timestamp"].isoformat()
            return jsonify(flow)
        else:
            return jsonify({"error": "Flow not found"}), 404
    
    except Exception as e:
        logger.error(f"Error getting flow: {e}")
        return jsonify({"error": str(e)}), 500


@app.route(f"{API_PREFIX}/nodes", methods=["GET"])
def get_nodes():
    """Get all network nodes."""
    try:
        limit = validate_limit(request.args.get("limit", 1000))
        nodes = neo4j_client.get_all_nodes(limit=limit)
        
        # Convert datetime objects to ISO format strings
        for node in nodes:
            if node.get("last_seen"):
                node["last_seen"] = node["last_seen"].isoformat()
        
        return jsonify({"nodes": nodes, "count": len(nodes)})
    
    except Exception as e:
        logger.error(f"Error getting nodes: {e}")
        return jsonify({"error": str(e)}), 500


@app.route(f"{API_PREFIX}/nodes/<ip>", methods=["GET"])
def get_node_connections(ip):
    """Get connections for a specific IP address."""
    try:
        limit = validate_limit(request.args.get("limit", 500))
        connections = neo4j_client.get_node_connections(ip, limit=limit)
        
        # Convert datetime objects to ISO format strings
        for conn in connections.get("outgoing", []):
            if conn.get("timestamp"):
                conn["timestamp"] = conn["timestamp"].isoformat()
        for conn in connections.get("incoming", []):
            if conn.get("timestamp"):
                conn["timestamp"] = conn["timestamp"].isoformat()
        
        return jsonify(connections)
    
    except Exception as e:
        logger.error(f"Error getting node connections: {e}")
        return jsonify({"error": str(e)}), 500


@app.route(f"{API_PREFIX}/timeline", methods=["GET"])
def get_timeline():
    """Get timeline data for playback."""
    try:
        start_time = parse_datetime(request.args.get("start_time"))
        end_time = parse_datetime(request.args.get("end_time"))
        interval_minutes = int(request.args.get("interval_minutes", 5))
        
        timeline = neo4j_client.get_timeline_data(
            start_time=start_time,
            end_time=end_time,
            interval_minutes=interval_minutes
        )
        
        # Convert datetime objects to ISO format strings
        for entry in timeline:
            if entry.get("timestamp"):
                entry["timestamp"] = entry["timestamp"].isoformat()
        
        return jsonify({"timeline": timeline})
    
    except Exception as e:
        logger.error(f"Error getting timeline: {e}")
        return jsonify({"error": str(e)}), 500


@app.route(f"{API_PREFIX}/stats", methods=["GET"])
def get_stats():
    """Get network statistics."""
    try:
        stats = neo4j_client.get_statistics()
        
        # Convert datetime objects to ISO format strings
        if stats.get("time_range"):
            tr = stats["time_range"]
            if tr.get("start"):
                tr["start"] = tr["start"].isoformat()
            if tr.get("end"):
                tr["end"] = tr["end"].isoformat()
        
        return jsonify(stats)
    
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({"error": str(e)}), 500


@app.route(f"{API_PREFIX}/search", methods=["GET"])
def search():
    """Search for nodes by IP or hostname."""
    try:
        query = request.args.get("q", "")
        limit = validate_limit(request.args.get("limit", 50))
        
        if not query:
            return jsonify({"nodes": [], "count": 0})
        
        nodes = neo4j_client.search_nodes(query, limit=limit)
        
        # Convert datetime objects to ISO format strings
        for node in nodes:
            if node.get("last_seen"):
                node["last_seen"] = node["last_seen"].isoformat()
        
        return jsonify({"nodes": nodes, "count": len(nodes)})
    
    except Exception as e:
        logger.error(f"Error searching: {e}")
        return jsonify({"error": str(e)}), 500


@app.route(f"{API_PREFIX}/graph", methods=["GET"])
def get_graph():
    """Get graph data for visualization (nodes and links)."""
    try:
        protocol = request.args.get("protocol")
        source_ip = request.args.get("source_ip")
        dest_ip = request.args.get("dest_ip")
        start_time = parse_datetime(request.args.get("start_time"))
        end_time = parse_datetime(request.args.get("end_time"))
        limit = validate_limit(request.args.get("limit", 500))
        
        flows = neo4j_client.get_all_flows(
            protocol=protocol,
            source_ip=source_ip,
            dest_ip=dest_ip,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        # Build nodes and links
        nodes_map = {}
        links = []
        
        for flow in flows:
            source_ip = flow["source_ip"]
            dest_ip = flow["dest_ip"]
            
            # Add nodes
            if source_ip not in nodes_map:
                nodes_map[source_ip] = {
                    "id": source_ip,
                    "ip": source_ip,
                    "group": 1
                }
            
            if dest_ip not in nodes_map:
                nodes_map[dest_ip] = {
                    "id": dest_ip,
                    "ip": dest_ip,
                    "group": 2
                }
            
            # Add link
            timestamp = flow["timestamp"]
            if isinstance(timestamp, datetime):
                timestamp = timestamp.isoformat()
            elif hasattr(timestamp, 'isoformat'):
                timestamp = timestamp.isoformat()
            
            links.append({
                "source": source_ip,
                "target": dest_ip,
                "protocol": flow["protocol"],
                "port": flow["port"],
                "timestamp": timestamp
            })
        
        nodes = list(nodes_map.values())
        
        return jsonify({
            "nodes": nodes,
            "links": links,
            "node_count": len(nodes),
            "link_count": len(links)
        })
    
    except Exception as e:
        logger.error(f"Error getting graph: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG
    
    logger.info(f"Starting Flask server on {FLASK_HOST}:{FLASK_PORT}")
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)