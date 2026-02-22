/**
 * Timeline visualization with playback controls.
 */
class TimelineVisualization {
    constructor(svgId) {
        this.svgId = svgId;
        this.svg = null;
        this.timelineData = [];
        this.currentTimeIndex = 0;
        this.isPlaying = false;
        this.playbackSpeed = 5;
        this.playbackInterval = null;
        this.margin = { top: 20, right: 20, bottom: 60, left: 60 };
        
        this.init();
    }

    init() {
        this.svg = d3.select(`#${this.svgId}`);
        this.updateDimensions();
        
        window.addEventListener('resize', () => {
            this.updateDimensions();
            if (this.timelineData.length > 0) {
                this.render();
            }
        });
    }

    updateDimensions() {
        const container = this.svg.node().getBoundingClientRect();
        this.width = container.width || 1200;
        this.height = container.height || 400;
        this.svg.attr('width', this.width).attr('height', this.height);
    }

    updateTimeline(data) {
        this.timelineData = data || [];
        this.currentTimeIndex = 0;
        this.render();
    }

    render() {
        if (this.timelineData.length === 0) {
            this.svg.selectAll('*').remove();
            this.svg.append('text')
                .attr('x', this.width / 2)
                .attr('y', this.height / 2)
                .attr('text-anchor', 'middle')
                .attr('fill', '#aaa')
                .text('No timeline data available');
            return;
        }

        this.svg.selectAll('*').remove();

        const chartWidth = this.width - this.margin.left - this.margin.right;
        const chartHeight = this.height - this.margin.top - this.margin.bottom;

        const g = this.svg.append('g')
            .attr('transform', `translate(${this.margin.left},${this.margin.top})`);

        // Parse timestamps
        const parsedData = this.timelineData.map(d => ({
            timestamp: new Date(d.timestamp),
            flowCount: d.flow_count || 0
        }));

        // Scales
        const xScale = d3.scaleTime()
            .domain(d3.extent(parsedData, d => d.timestamp))
            .range([0, chartWidth]);

        const yScale = d3.scaleLinear()
            .domain([0, d3.max(parsedData, d => d.flowCount)])
            .nice()
            .range([chartHeight, 0]);

        // X Axis - with date and time (e.g., "2026-02-22 14:30")
        const xAxis = d3.axisBottom(xScale)
            .ticks(8)  // Fewer ticks to avoid crowding
            .tickFormat(d3.timeFormat('%Y-%m-%d %H:%M'));

        g.append('g')
            .attr('class', 'axis')
            .attr('transform', `translate(0,${chartHeight})`)
            .call(xAxis)
            .selectAll('text')
            .style('fill', '#aaa')
            .attr('transform', 'rotate(-35)')  // Slight rotation for longer labels
            .attr('dx', '-0.5em')
            .attr('dy', '0.3em');

        // Y Axis
        const yAxis = d3.axisLeft(yScale)
            .ticks(5);

        g.append('g')
            .attr('class', 'axis')
            .call(yAxis)
            .selectAll('text')
            .style('fill', '#aaa');

        // Line generator
        const line = d3.line()
            .x(d => xScale(d.timestamp))
            .y(d => yScale(d.flowCount))
            .curve(d3.curveMonotoneX);

        // Area generator
        const area = d3.area()
            .x(d => xScale(d.timestamp))
            .y0(chartHeight)
            .y1(d => yScale(d.flowCount))
            .curve(d3.curveMonotoneX);

        // Add area
        g.append('path')
            .datum(parsedData)
            .attr('fill', 'rgba(74, 158, 255, 0.2)')
            .attr('d', area);

        // Add line
        g.append('path')
            .datum(parsedData)
            .attr('fill', 'none')
            .attr('stroke', '#4a9eff')
            .attr('stroke-width', 2)
            .attr('d', line);

        // Add dots
        g.selectAll('.dot')
            .data(parsedData)
            .enter()
            .append('circle')
            .attr('class', 'dot')
            .attr('cx', d => xScale(d.timestamp))
            .attr('cy', d => yScale(d.flowCount))
            .attr('r', 4)
            .attr('fill', '#4a9eff')
            .on('mouseover', (event, d) => {
                this.showTooltip(event, d);
            })
            .on('mouseout', () => {
                this.hideTooltip();
            });

        // Store scales and chart dimensions for later updates
        this.g = g;
        this.xScale = xScale;
        this.yScale = yScale;
        this.chartHeight = chartHeight;
        this.chartWidth = chartWidth;

        // Add current time indicator
        this.updateTimeIndicator();
    }

    updateTimeIndicator() {
        if (!this.g || !this.xScale || !this.timelineData.length) return;

        // Remove existing indicator
        this.g.selectAll('.time-indicator').remove();

        if (this.currentTimeIndex >= 0 && this.currentTimeIndex < this.timelineData.length) {
            const currentData = this.timelineData[this.currentTimeIndex];
            const currentTime = new Date(currentData.timestamp);
            const x = this.xScale(currentTime);

            // Add line
            this.g.append('line')
                .attr('class', 'time-indicator')
                .attr('x1', x)
                .attr('x2', x)
                .attr('y1', 0)
                .attr('y2', this.chartHeight)
                .attr('stroke', '#ff6b6b')
                .attr('stroke-width', 2)
                .attr('stroke-dasharray', '5,5');

            // Add circle
            this.g.append('circle')
                .attr('class', 'time-indicator')
                .attr('cx', x)
                .attr('cy', 0)
                .attr('r', 6)
                .attr('fill', '#ff6b6b');

            // Update status with full date and time
            document.getElementById('timelineStatus').textContent = 
                `Time: ${d3.timeFormat('%Y-%m-%d %H:%M:%S')(currentTime)} | Flows: ${currentData.flow_count || 0}`;
        }
    }

    showTooltip(event, d) {
        const tooltip = d3.select('body').append('div')
            .attr('class', 'tooltip')
            .style('opacity', 0)
            .style('position', 'absolute')
            .style('background', 'rgba(0, 0, 0, 0.9)')
            .style('color', 'white')
            .style('padding', '0.5rem')
            .style('border-radius', '4px')
            .style('pointer-events', 'none');

        tooltip.transition()
            .duration(200)
            .style('opacity', 1);

        tooltip.html(`
            <strong>Time:</strong> ${d3.timeFormat('%Y-%m-%d %H:%M:%S')(d.timestamp)}<br>
            <strong>Flows:</strong> ${d.flowCount}
        `)
        .style('left', (event.pageX + 10) + 'px')
        .style('top', (event.pageY - 10) + 'px');
    }

    hideTooltip() {
        d3.selectAll('.tooltip').remove();
    }

    play() {
        if (this.isPlaying) return;
        
        this.isPlaying = true;
        document.getElementById('playBtn').disabled = true;
        document.getElementById('pauseBtn').disabled = false;

        this.playbackInterval = setInterval(() => {
            this.currentTimeIndex++;
            
            if (this.currentTimeIndex >= this.timelineData.length) {
                this.pause();
                this.currentTimeIndex = this.timelineData.length - 1;
                return;
            }

            this.updateTimeIndicator();
        }, 1000 / this.playbackSpeed);
    }

    pause() {
        this.isPlaying = false;
        document.getElementById('playBtn').disabled = false;
        document.getElementById('pauseBtn').disabled = true;

        if (this.playbackInterval) {
            clearInterval(this.playbackInterval);
            this.playbackInterval = null;
        }
    }

    reset() {
        this.pause();
        this.currentTimeIndex = 0;
        this.updateTimeIndicator();
        document.getElementById('timelineStatus').textContent = 'Ready';
    }

    setPlaybackSpeed(speed) {
        this.playbackSpeed = speed;
        if (this.isPlaying) {
            this.pause();
            this.play();
        }
    }
}