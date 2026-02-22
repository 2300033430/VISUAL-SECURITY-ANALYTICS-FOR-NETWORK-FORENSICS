"""
Neo4j database client for network forensics data.
"""
from neo4j import GraphDatabase
from typing import List, Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class Neo4jClient:
    """Client for interacting with Neo4j database."""
    
    def __init__(self, uri: str, user: str, password: str):
        """Initialize Neo4j driver."""
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self._verify_connectivity()
    
    def _verify_connectivity(self):
        """Verify database connectivity."""
        try:
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info("Successfully connected to Neo4j")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise
    
    def close(self):
        """Close the database connection."""
        self.driver.close()
    
    def create_schema(self):
        """Create database schema (constraints and indexes)."""
        with self.driver.session() as session:
            # Create constraints
            session.run("""
                CREATE CONSTRAINT node_ip IF NOT EXISTS
                FOR (n:Node) REQUIRE n.ip IS UNIQUE
            """)
            
            session.run("""
                CREATE CONSTRAINT flow_id IF NOT EXISTS
                FOR (f:Flow) REQUIRE f.id IS UNIQUE
            """)
            
            # Create indexes for better query performance
            session.run("CREATE INDEX node_ip_index IF NOT EXISTS FOR (n:Node) ON (n.ip)")
            session.run("CREATE INDEX flow_timestamp_index IF NOT EXISTS FOR (f:Flow) ON (f.timestamp)")
            session.run("CREATE INDEX flow_protocol_index IF NOT EXISTS FOR (f:Flow) ON (f.protocol)")
            
            logger.info("Database schema created successfully")
    
    def create_node(self, ip: str, hostname: Optional[str] = None, 
                    node_type: str = "host") -> Dict:
        """Create or update a network node."""
        with self.driver.session() as session:
            result = session.run("""
                MERGE (n:Node {ip: $ip})
                SET n.hostname = COALESCE($hostname, n.hostname),
                    n.type = COALESCE($type, n.type),
                    n.last_seen = datetime()
                RETURN n.ip as ip, n.hostname as hostname, n.type as type
            """, ip=ip, hostname=hostname, type=node_type)
            
            record = result.single()
            return dict(record) if record else None
    
    def create_flow(self, source_ip: str, dest_ip: str, protocol: str,
                   port: int, timestamp: datetime, bytes_sent: int = 0,
                   bytes_received: int = 0, flags: Optional[str] = None) -> Dict:
        """Create a network flow connection."""
        with self.driver.session() as session:
            # Ensure nodes exist
            self.create_node(source_ip)
            self.create_node(dest_ip)
            
            # Create flow
            result = session.run("""
                MATCH (src:Node {ip: $source_ip})
                MATCH (dst:Node {ip: $dest_ip})
                CREATE (f:Flow {
                    id: randomUUID(),
                    protocol: $protocol,
                    port: $port,
                    timestamp: $timestamp,
                    bytes_sent: $bytes_sent,
                    bytes_received: $bytes_received,
                    flags: $flags
                })
                CREATE (src)-[:CONNECTS_TO]->(f)
                CREATE (f)-[:CONNECTS_TO]->(dst)
                RETURN f.id as id, f.protocol as protocol, f.port as port,
                       f.timestamp as timestamp, f.bytes_sent as bytes_sent,
                       f.bytes_received as bytes_received
            """, source_ip=source_ip, dest_ip=dest_ip, protocol=protocol,
                port=port, timestamp=timestamp, bytes_sent=bytes_sent,
                bytes_received=bytes_received, flags=flags)
            
            record = result.single()
            return dict(record) if record else None
    
    def get_all_nodes(self, limit: int = 1000) -> List[Dict]:
        """Get all network nodes."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (n:Node)
                RETURN n.ip as ip, n.hostname as hostname, n.type as type,
                       n.last_seen as last_seen
                LIMIT $limit
            """, limit=limit)
            
            return [dict(record) for record in result]
    
    def get_all_flows(self, protocol: Optional[str] = None,
                     source_ip: Optional[str] = None,
                     dest_ip: Optional[str] = None,
                     start_time: Optional[datetime] = None,
                     end_time: Optional[datetime] = None,
                     limit: int = 1000) -> List[Dict]:
        """Get network flows with optional filters."""
        with self.driver.session() as session:
            query = """
                MATCH (src:Node)-[:CONNECTS_TO]->(f:Flow)-[:CONNECTS_TO]->(dst:Node)
                WHERE 1=1
            """
            params = {"limit": limit}
            
            if protocol:
                query += " AND f.protocol = $protocol"
                params["protocol"] = protocol
            
            if source_ip:
                query += " AND src.ip = $source_ip"
                params["source_ip"] = source_ip
            
            if dest_ip:
                query += " AND dst.ip = $dest_ip"
                params["dest_ip"] = dest_ip
            
            if start_time:
                query += " AND f.timestamp >= $start_time"
                params["start_time"] = start_time
            
            if end_time:
                query += " AND f.timestamp <= $end_time"
                params["end_time"] = end_time
            
            query += """
                RETURN f.id as id, src.ip as source_ip, dst.ip as dest_ip,
                       f.protocol as protocol, f.port as port,
                       f.timestamp as timestamp, f.bytes_sent as bytes_sent,
                       f.bytes_received as bytes_received, f.flags as flags
                ORDER BY f.timestamp DESC
                LIMIT $limit
            """
            
            result = session.run(query, params)
            return [dict(record) for record in result]
    
    def get_flow_by_id(self, flow_id: str) -> Optional[Dict]:
        """Get a specific flow by ID."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (src:Node)-[:CONNECTS_TO]->(f:Flow)-[:CONNECTS_TO]->(dst:Node)
                WHERE f.id = $flow_id
                RETURN f.id as id, src.ip as source_ip, dst.ip as dest_ip,
                       f.protocol as protocol, f.port as port,
                       f.timestamp as timestamp, f.bytes_sent as bytes_sent,
                       f.bytes_received as bytes_received, f.flags as flags
            """, flow_id=flow_id)
            
            record = result.single()
            return dict(record) if record else None
    
    def get_node_connections(self, ip: str, limit: int = 500) -> Dict:
        """Get all connections for a specific node."""
        with self.driver.session() as session:
            # Get outgoing connections
            outgoing = session.run("""
                MATCH (src:Node {ip: $ip})-[:CONNECTS_TO]->(f:Flow)-[:CONNECTS_TO]->(dst:Node)
                RETURN f.id as id, dst.ip as dest_ip, f.protocol as protocol,
                       f.port as port, f.timestamp as timestamp,
                       f.bytes_sent as bytes_sent, f.bytes_received as bytes_received
                ORDER BY f.timestamp DESC
                LIMIT $limit
            """, ip=ip, limit=limit)
            
            # Get incoming connections
            incoming = session.run("""
                MATCH (src:Node)-[:CONNECTS_TO]->(f:Flow)-[:CONNECTS_TO]->(dst:Node {ip: $ip})
                RETURN f.id as id, src.ip as source_ip, f.protocol as protocol,
                       f.port as port, f.timestamp as timestamp,
                       f.bytes_sent as bytes_sent, f.bytes_received as bytes_received
                ORDER BY f.timestamp DESC
                LIMIT $limit
            """, ip=ip, limit=limit)
            
            return {
                "ip": ip,
                "outgoing": [dict(record) for record in outgoing],
                "incoming": [dict(record) for record in incoming]
            }
    
    def get_timeline_data(self, start_time: Optional[datetime] = None,
                         end_time: Optional[datetime] = None,
                         interval_minutes: int = 5) -> List[Dict]:
        """
        Get timeline data aggregated by time intervals.
        Uses a binning approach with epoch seconds.
        """
        with self.driver.session() as session:
            # Build base query with optional time filters
            match_clause = "MATCH (f:Flow)"
            where_clause = "WHERE 1=1"
            params = {"interval_minutes": interval_minutes}
            
            if start_time:
                where_clause += " AND f.timestamp >= $start_time"
                params["start_time"] = start_time
            if end_time:
                where_clause += " AND f.timestamp <= $end_time"
                params["end_time"] = end_time
            
            # Compute bin start timestamp by:
            # 1. Get epoch seconds of flow timestamp
            # 2. Compute bin index: floor(epoch_seconds / (interval_minutes*60))
            # 3. Multiply back to get bin start epoch
            query = f"""
                {match_clause}
                {where_clause}
                WITH f,
                     f.timestamp.epochSeconds as epoch_seconds
                WITH f,
                     epoch_seconds,
                     toInteger(floor(epoch_seconds / ($interval_minutes * 60))) as bin_index
                WITH bin_index,
                     min(f.timestamp) as bin_timestamp,
                     count(f) as flow_count
                RETURN bin_timestamp as timestamp, flow_count
                ORDER BY bin_timestamp
            """
            
            result = session.run(query, params)
            return [dict(record) for record in result]
    
    def get_statistics(self) -> Dict:
        """Get network statistics."""
        with self.driver.session() as session:
            stats = {}
            
            # Total nodes
            result = session.run("MATCH (n:Node) RETURN count(n) as count")
            stats["total_nodes"] = result.single()["count"]
            
            # Total flows
            result = session.run("MATCH (f:Flow) RETURN count(f) as count")
            stats["total_flows"] = result.single()["count"]
            
            # Protocols
            result = session.run("""
                MATCH (f:Flow)
                RETURN f.protocol as protocol, count(*) as count
                ORDER BY count DESC
            """)
            stats["protocols"] = [dict(record) for record in result]
            
            # Time range
            result = session.run("""
                MATCH (f:Flow)
                RETURN min(f.timestamp) as start_time, max(f.timestamp) as end_time
            """)
            time_range = result.single()
            stats["time_range"] = {
                "start": time_range["start_time"] if time_range["start_time"] else None,
                "end": time_range["end_time"] if time_range["end_time"] else None
            }
            
            return stats
    
    def search_nodes(self, query: str, limit: int = 50) -> List[Dict]:
        """Search for nodes by IP or hostname."""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (n:Node)
                WHERE n.ip CONTAINS $query OR n.hostname CONTAINS $query
                RETURN n.ip as ip, n.hostname as hostname, n.type as type
                LIMIT $limit
            """, query=query, limit=limit)
            
            return [dict(record) for record in result]