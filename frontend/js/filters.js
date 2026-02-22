/**
 * Filter management for network forensics visualization.
 */
class FilterManager {
    constructor(app) {
        this.app = app;
        this.currentFilters = {};
        this.init();
    }

    init() {
        // Apply filters button
        document.getElementById('applyFilters').addEventListener('click', () => {
            this.applyFilters();
        });

        // Clear filters button
        document.getElementById('clearFilters').addEventListener('click', () => {
            this.clearFilters();
        });

        // Search button
        document.getElementById('searchBtn').addEventListener('click', () => {
            this.performSearch();
        });

        // Search on Enter key
        document.getElementById('searchInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.performSearch();
            }
        });
    }

    applyFilters() {
        const filters = {};

        // Protocol filter
        const protocol = document.getElementById('protocolFilter').value;
        if (protocol) {
            filters.protocol = protocol;
        }

        // Source IP filter
        const sourceIp = document.getElementById('sourceIpFilter').value.trim();
        if (sourceIp) {
            filters.source_ip = sourceIp;
        }

        // Destination IP filter
        const destIp = document.getElementById('destIpFilter').value.trim();
        if (destIp) {
            filters.dest_ip = destIp;
        }

        // Time range filters
        const startTime = document.getElementById('timeRangeStart').value;
        if (startTime) {
            filters.start_time = new Date(startTime).toISOString();
        }

        const endTime = document.getElementById('timeRangeEnd').value;
        if (endTime) {
            filters.end_time = new Date(endTime).toISOString();
        }

        this.currentFilters = filters;
        this.app.applyFilters(filters);
    }

    clearFilters() {
        // Reset all filter inputs
        document.getElementById('protocolFilter').value = '';
        document.getElementById('sourceIpFilter').value = '';
        document.getElementById('destIpFilter').value = '';
        document.getElementById('timeRangeStart').value = '';
        document.getElementById('timeRangeEnd').value = '';

        // Clear current filters and reload data
        this.currentFilters = {};
        this.app.applyFilters({});
    }

    async performSearch() {
        const query = document.getElementById('searchInput').value.trim();
        const resultsDiv = document.getElementById('searchResults');

        if (!query) {
            resultsDiv.innerHTML = '<p style="color: #aaa;">Enter a search query</p>';
            return;
        }

        resultsDiv.innerHTML = '<p style="color: #aaa;">Searching...</p>';

        try {
            const nodes = await this.app.searchNodes(query);

            if (nodes.length === 0) {
                resultsDiv.innerHTML = '<p style="color: #aaa;">No results found</p>';
                return;
            }

            const resultsHtml = nodes.map(node => `
                <div class="search-result-item" onclick="filterManager.selectNode('${node.ip}')">
                    <strong>${node.ip}</strong><br>
                    ${node.hostname ? `<small>${node.hostname}</small>` : ''}
                    ${node.type ? `<small style="color: #4a9eff;">[${node.type}]</small>` : ''}
                </div>
            `).join('');

            resultsDiv.innerHTML = resultsHtml;
        } catch (error) {
            console.error('Search error:', error);
            resultsDiv.innerHTML = '<p style="color: #ff6b6b;">Error performing search</p>';
        }
    }

    selectNode(ip) {
        // Set destination IP filter and apply
        document.getElementById('destIpFilter').value = ip;
        this.applyFilters();

        // Also try to highlight in graph view
        if (window.app && window.app.graphView) {
            // Scroll to node details if available
            const nodeDetails = document.getElementById('nodeDetails');
            if (nodeDetails) {
                nodeDetails.scrollIntoView({ behavior: 'smooth' });
            }
        }
    }
}

// Make filterManager globally accessible
// It will be set when FilterManager is instantiated in app.js
