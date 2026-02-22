/**
 * Main application controller for Network Forensics Visualization.
 */
const API_BASE_URL = 'http://localhost:5000/api';

class NetworkForensicsApp {
    constructor() {
        this.currentFilters = {};
        this.graphView = null;
        this.timelineView = null;
        this.filters = null;
        this.stats = null;
    }

    async init() {
        // Initialize components
        this.graphView = new GraphVisualization('graphSvg', 'graphTooltip', 'nodeDetailsContent');
        this.timelineView = new TimelineVisualization('timelineSvg');
        this.filters = new FilterManager(this);
        window.filterManager = this.filters; // Make globally accessible

        // Setup event listeners
        this.setupEventListeners();

        // Load initial data
        await this.loadStatistics();
        await this.loadGraphData();
        await this.loadTimelineData();
    }

    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', (e) => {
                const tabName = e.target.dataset.tab;
                this.switchTab(tabName);
            });
        });

        // Graph controls
        document.getElementById('showLabels').addEventListener('change', (e) => {
            this.graphView.toggleLabels(e.target.checked);
        });

        document.getElementById('enableClustering').addEventListener('change', (e) => {
            this.graphView.toggleClustering(e.target.checked);
        });

        document.getElementById('linkDistance').addEventListener('input', (e) => {
            this.graphView.setLinkDistance(parseInt(e.target.value));
        });

        document.getElementById('resetView').addEventListener('click', () => {
            this.graphView.resetView();
        });

        // Timeline controls
        document.getElementById('playBtn').addEventListener('click', () => {
            this.timelineView.play();
        });

        document.getElementById('pauseBtn').addEventListener('click', () => {
            this.timelineView.pause();
        });

        document.getElementById('resetBtn').addEventListener('click', () => {
            this.timelineView.reset();
        });

        document.getElementById('playbackSpeed').addEventListener('input', (e) => {
            const speed = parseInt(e.target.value);
            document.getElementById('speedValue').textContent = speed + 'x';
            this.timelineView.setPlaybackSpeed(speed);
        });
    }

    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab').forEach(tab => {
            tab.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update views
        document.querySelectorAll('.view').forEach(view => {
            view.classList.remove('active');
        });
        document.getElementById(`${tabName}View`).classList.add('active');
    }

    async loadStatistics() {
        try {
            const response = await fetch(`${API_BASE_URL}/stats`);
            const data = await response.json();
            this.stats = data;

            // Update header stats
            const statsHtml = `
                <span>Nodes: ${data.total_nodes} | Flows: ${data.total_flows}</span>
            `;
            document.getElementById('headerStats').innerHTML = statsHtml;
        } catch (error) {
            console.error('Error loading statistics:', error);
        }
    }

    async loadGraphData(filters = {}) {
        try {
            const params = new URLSearchParams();
            if (filters.protocol) params.append('protocol', filters.protocol);
            if (filters.source_ip) params.append('source_ip', filters.source_ip);
            if (filters.dest_ip) params.append('dest_ip', filters.dest_ip);
            if (filters.start_time) params.append('start_time', filters.start_time);
            if (filters.end_time) params.append('end_time', filters.end_time);
            params.append('limit', filters.limit || 500);

            const response = await fetch(`${API_BASE_URL}/graph?${params}`);
            const data = await response.json();
            
            this.graphView.updateGraph(data.nodes, data.links);
        } catch (error) {
            console.error('Error loading graph data:', error);
            alert('Failed to load graph data. Make sure the backend server is running.');
        }
    }

    async loadTimelineData(filters = {}) {
        try {
            const params = new URLSearchParams();
            if (filters.start_time) params.append('start_time', filters.start_time);
            if (filters.end_time) params.append('end_time', filters.end_time);
            params.append('interval_minutes', 5);

            const response = await fetch(`${API_BASE_URL}/timeline?${params}`);
            const data = await response.json();
            
            this.timelineView.updateTimeline(data.timeline);
        } catch (error) {
            console.error('Error loading timeline data:', error);
        }
    }

    async searchNodes(query) {
        try {
            const response = await fetch(`${API_BASE_URL}/search?q=${encodeURIComponent(query)}`);
            const data = await response.json();
            return data.nodes;
        } catch (error) {
            console.error('Error searching nodes:', error);
            return [];
        }
    }

    applyFilters(filters) {
        this.currentFilters = filters;
        this.loadGraphData(filters);
        this.loadTimelineData(filters);
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new NetworkForensicsApp();
    window.app.init();
});
