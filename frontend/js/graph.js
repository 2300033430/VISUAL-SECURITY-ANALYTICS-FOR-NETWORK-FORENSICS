/**
 * Graph visualization using D3.js force-directed layout.
 * Nodes are colored based on IP address (internal vs external).
 * Internal IPs → white, External IPs → red.
 */
class GraphVisualization {
    constructor(svgId, tooltipId, detailsContentId) {
        this.svgId = svgId;
        this.tooltipId = tooltipId;
        this.detailsContentId = detailsContentId;
        this.svg = null;
        this.width = 0;
        this.height = 0;
        this.simulation = null;
        this.nodes = [];
        this.links = [];
        this.showLabels = true;
        this.enableClustering = false;
        this.linkDistance = 50;
        this.selectedNode = null;
        this.transform = d3.zoomIdentity;

        this.init();
    }

    init() {
        this.svg = d3.select(`#${this.svgId}`);
        this.updateDimensions();

        // Container for zoom/pan
        this.container = this.svg.append('g');

        // Zoom behavior
        this.zoom = d3.zoom()
            .scaleExtent([0.1, 4])
            .on('zoom', (event) => {
                this.transform = event.transform;
                this.container.attr('transform', event.transform);
            });
        this.svg.call(this.zoom);

        // Tooltip
        this.tooltip = d3.select(`#${this.tooltipId}`);

        // Force simulation
        this.simulation = d3.forceSimulation()
            .force('link', d3.forceLink().id(d => d.id).distance(this.linkDistance))
            .force('charge', d3.forceManyBody().strength(-200))
            .force('center', d3.forceCenter(this.width / 2, this.height / 2))
            .force('collision', d3.forceCollide().radius(30))
            .on('tick', () => this.tick());

        // Resize handler
        window.addEventListener('resize', () => {
            this.updateDimensions();
            this.simulation.force('center', d3.forceCenter(this.width / 2, this.height / 2));
            this.simulation.alpha(0.3).restart();
        });
    }

    updateDimensions() {
        const container = this.svg.node().getBoundingClientRect();
        this.width = container.width || 1200;
        this.height = container.height || 800;
        this.svg.attr('width', this.width).attr('height', this.height);
    }

    /**
     * Determine node color based on IP address.
     * Internal (private) IPs → white (#ffffff)
     * External (public) IPs → red (#ff6b6b)
     */
    getNodeColor(node) {
        const ip = node.ip || node.id; // node.id might be the IP

        // Private IP ranges:
        // 10.0.0.0 – 10.255.255.255
        // 172.16.0.0 – 172.31.255.255
        // 192.168.0.0 – 192.168.255.255
        const isPrivate =
            ip.startsWith('10.') ||
            ip.startsWith('192.168.') ||
            /^172\.(1[6-9]|2[0-9]|3[0-1])\./.test(ip);

        return isPrivate ? '#ffffff' : '#ff6b6b';
    }

    updateGraph(nodes, links) {
        this.nodes = nodes || [];
        this.links = links || [];

        this.simulation.stop();
        this.container.selectAll('*').remove();

        if (this.nodes.length === 0) {
            this.container.append('text')
                .attr('x', this.width / 2)
                .attr('y', this.height / 2)
                .attr('text-anchor', 'middle')
                .attr('fill', '#aaa')
                .text('No data to display');
            return;
        }

        // Apply clustering if enabled
        let processedNodes = this.nodes;
        if (this.enableClustering) {
            processedNodes = this.clusterNodes(this.nodes);
        }

        // Links
        this.link = this.container.append('g')
            .selectAll('line')
            .data(this.links)
            .enter()
            .append('line')
            .attr('class', 'link')
            .attr('stroke', '#666')
            .attr('stroke-opacity', 0.6)
            .attr('stroke-width', 1)
            .on('mouseover', (event, d) => this.showLinkTooltip(event, d))
            .on('mouseout', () => this.hideTooltip());

        // Nodes
        this.node = this.container.append('g')
            .selectAll('circle')
            .data(processedNodes)
            .enter()
            .append('circle')
            .attr('class', 'node')
            .attr('r', 8)
            .attr('fill', d => this.getNodeColor(d))
            .call(d3.drag()
                .on('start', (event, d) => this.dragstarted(event, d))
                .on('drag', (event, d) => this.dragged(event, d))
                .on('end', (event, d) => this.dragended(event, d)))
            .on('mouseover', (event, d) => this.showNodeTooltip(event, d))
            .on('mouseout', () => this.hideTooltip())
            .on('click', (event, d) => this.showNodeDetails(d));

        // Labels
        if (this.showLabels) {
            this.labels = this.container.append('g')
                .selectAll('text')
                .data(processedNodes)
                .enter()
                .append('text')
                .attr('class', 'node-label')
                .attr('dx', 12)
                .attr('dy', 4)
                .text(d => d.ip || d.id);
        }

        // Start simulation
        this.simulation.nodes(processedNodes);
        this.simulation.force('link').links(this.links);
        this.simulation.alpha(1).restart();
    }

    tick() {
        this.node
            .attr('cx', d => d.x)
            .attr('cy', d => d.y);

        this.link
            .attr('x1', d => d.source.x)
            .attr('y1', d => d.source.y)
            .attr('x2', d => d.target.x)
            .attr('y2', d => d.target.y);

        if (this.showLabels && this.labels) {
            this.labels
                .attr('x', d => d.x)
                .attr('y', d => d.y);
        }
    }

    dragstarted(event, d) {
        if (!event.active) this.simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
    }

    dragged(event, d) {
        d.fx = event.x;
        d.fy = event.y;
    }

    dragended(event, d) {
        if (!event.active) this.simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
    }

    showNodeTooltip(event, node) {
        this.tooltip
            .style('display', 'block')
            .style('left', (event.pageX + 10) + 'px')
            .style('top', (event.pageY - 20) + 'px')
            .html(`
                <strong>IP:</strong> ${node.ip || node.id}<br>
                ${node.hostname ? `<strong>Hostname:</strong> ${node.hostname}<br>` : ''}
                <strong>Type:</strong> ${node.type || 'unknown'}
            `);
    }

    showLinkTooltip(event, link) {
        this.tooltip
            .style('display', 'block')
            .style('left', (event.pageX + 10) + 'px')
            .style('top', (event.pageY - 20) + 'px')
            .html(`
                <strong>Protocol:</strong> ${link.protocol}<br>
                <strong>Port:</strong> ${link.port}<br>
                <strong>Time:</strong> ${new Date(link.timestamp).toLocaleString()}
            `);
    }

    hideTooltip() {
        this.tooltip.style('display', 'none');
    }

    async showNodeDetails(node) {
        this.selectedNode = node;
        const detailsDiv = document.getElementById(this.detailsContentId);
        
        try {
            const response = await fetch(`http://localhost:5000/api/nodes/${node.ip || node.id}`);
            const data = await response.json();
            
            let html = `<h4>Node: ${node.ip || node.id}</h4>`;
            
            if (data.outgoing && data.outgoing.length > 0) {
                html += '<h5>Outgoing Connections:</h5><ul>';
                data.outgoing.forEach(flow => {
                    html += `<li>→ ${flow.dest_ip} (${flow.protocol}:${flow.port}) ${new Date(flow.timestamp).toLocaleString()}</li>`;
                });
                html += '</ul>';
            }
            
            if (data.incoming && data.incoming.length > 0) {
                html += '<h5>Incoming Connections:</h5><ul>';
                data.incoming.forEach(flow => {
                    html += `<li>← ${flow.source_ip} (${flow.protocol}:${flow.port}) ${new Date(flow.timestamp).toLocaleString()}</li>`;
                });
                html += '</ul>';
            }
            
            if ((!data.outgoing || data.outgoing.length === 0) && (!data.incoming || data.incoming.length === 0)) {
                html += '<p>No connections found.</p>';
            }
            
            detailsDiv.innerHTML = html;
        } catch (error) {
            console.error('Error fetching node details:', error);
            detailsDiv.innerHTML = '<p>Error loading details.</p>';
        }
    }

    clusterNodes(nodes) {
        // Simple /24 subnet clustering (just marks clusterId, doesn't merge)
        return nodes.map(node => {
            const parts = (node.ip || node.id).split('.');
            if (parts.length === 4) {
                node.clusterId = parts.slice(0, 3).join('.');
            } else {
                node.clusterId = node.ip || node.id;
            }
            return node;
        });
    }

    resetView() {
        this.transform = d3.zoomIdentity;
        this.svg.transition()
            .duration(750)
            .call(this.zoom.transform, d3.zoomIdentity);
    }

    toggleLabels(show) {
        this.showLabels = show;
        if (show) {
            if (!this.labels) {
                this.labels = this.container.append('g')
                    .selectAll('text')
                    .data(this.simulation.nodes())
                    .enter()
                    .append('text')
                    .attr('class', 'node-label')
                    .attr('dx', 12)
                    .attr('dy', 4)
                    .text(d => d.ip || d.id);
            } else {
                this.labels.style('display', 'block');
            }
        } else {
            if (this.labels) {
                this.labels.style('display', 'none');
            }
        }
    }

    toggleClustering(enable) {
        this.enableClustering = enable;
        this.updateGraph(this.nodes, this.links);
    }

    setLinkDistance(distance) {
        this.linkDistance = distance;
        this.simulation.force('link').distance(distance);
        this.simulation.alpha(0.3).restart();
    }
}