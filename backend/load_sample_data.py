"""
Generate and load sample network flow data for testing.
"""
from neo4j_client import Neo4jClient
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from datetime import datetime, timedelta
import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample data configuration
PROTOCOLS = ["TCP", "UDP", "HTTP", "HTTPS", "DNS", "SSH", "FTP", "SMTP"]
COMMON_PORTS = {
    "HTTP": 80,
    "HTTPS": 443,
    "DNS": 53,
    "SSH": 22,
    "FTP": 21,
    "SMTP": 25,
    "TCP": None,
    "UDP": None
}


def generate_ip():
    """Generate a random IP address."""
    return f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"


def generate_internal_ip():
    """Generate a random internal IP address."""
    return f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}"


def generate_sample_data(client: Neo4jClient, num_flows: int = 1000, 
                        days_back: int = 7):
    """Generate sample network flow data."""
    logger.info(f"Generating {num_flows} network flows...")
    
    # Create some known nodes (internal network)
    internal_ips = [generate_internal_ip() for _ in range(20)]
    external_ips = [generate_ip() for _ in range(50)]
    
    # Create all nodes first
    logger.info("Creating network nodes...")
    for ip in internal_ips + external_ips:
        client.create_node(ip, node_type="host" if ip.startswith("192.168") else "external")
    
    # Generate flows
    start_time = datetime.now() - timedelta(days=days_back)
    
    for i in range(num_flows):
        if (i + 1) % 100 == 0:
            logger.info(f"Created {i + 1}/{num_flows} flows...")
        
        # Randomly select source and destination
        if random.random() < 0.7:  # 70% internal to external
            source_ip = random.choice(internal_ips)
            dest_ip = random.choice(external_ips)
        else:  # 30% internal to internal
            source_ip = random.choice(internal_ips)
            dest_ip = random.choice(internal_ips)
        
        # Select protocol
        protocol = random.choice(PROTOCOLS)
        
        # Select port
        port = COMMON_PORTS.get(protocol)
        if port is None:
            port = random.randint(1024, 65535)
        
        # Generate timestamp (distributed over time period)
        time_offset = random.random() * days_back * 24 * 3600
        timestamp = start_time + timedelta(seconds=time_offset)
        
        # Generate bytes
        bytes_sent = random.randint(100, 1000000)
        bytes_received = random.randint(100, 1000000)
        
        # Create flow
        client.create_flow(
            source_ip=source_ip,
            dest_ip=dest_ip,
            protocol=protocol,
            port=port,
            timestamp=timestamp,
            bytes_sent=bytes_sent,
            bytes_received=bytes_received
        )
    
    logger.info(f"Successfully created {num_flows} network flows")


def create_suspicious_pattern(client: Neo4jClient):
    """Create a suspicious pattern (e.g., port scanning)."""
    logger.info("Creating suspicious pattern (port scanning)...")
    
    attacker_ip = generate_internal_ip()
    victim_ip = generate_internal_ip()
    
    client.create_node(attacker_ip, node_type="host")
    client.create_node(victim_ip, node_type="host")
    
    # Simulate port scanning
    start_time = datetime.now() - timedelta(hours=2)
    for port in range(20, 30):  # Scan ports 20-29
        timestamp = start_time + timedelta(minutes=port - 20)
        client.create_flow(
            source_ip=attacker_ip,
            dest_ip=victim_ip,
            protocol="TCP",
            port=port,
            timestamp=timestamp,
            bytes_sent=100,
            bytes_received=0,
            flags="SYN"
        )
    
    logger.info(f"Created suspicious pattern: {attacker_ip} -> {victim_ip}")


def main():
    """Main function to load sample data."""
    try:
        client = Neo4jClient(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
        
        # Check if data already exists
        stats = client.get_statistics()
        if stats["total_flows"] > 0:
            response = input(f"Database already contains {stats['total_flows']} flows. "
                           "Do you want to add more? (y/n): ")
            if response.lower() != 'y':
                logger.info("Aborted.")
                client.close()
                return
        
        # Generate sample data
        num_flows = int(input("Enter number of flows to generate (default 1000): ") or "1000")
        days_back = int(input("Enter number of days back for timestamps (default 7): ") or "7")
        
        generate_sample_data(client, num_flows=num_flows, days_back=days_back)
        create_suspicious_pattern(client)
        
        # Display statistics
        stats = client.get_statistics()
        logger.info("\n=== Database Statistics ===")
        logger.info(f"Total Nodes: {stats['total_nodes']}")
        logger.info(f"Total Flows: {stats['total_flows']}")
        logger.info(f"Protocols: {[p['protocol'] for p in stats['protocols']]}")
        
        client.close()
        logger.info("Sample data loaded successfully!")
    
    except Exception as e:
        logger.error(f"Failed to load sample data: {e}")
        raise


if __name__ == "__main__":
    main()
