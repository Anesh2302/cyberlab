let activityChart;

document.addEventListener('DOMContentLoaded', () => {
    initChart();
    startSSE();
    loadDashboardStats();
    
    // Refresh stats every 30s
    setInterval(loadDashboardStats, 30000);
});

function initChart() {
    const ctx = document.getElementById('activityChart').getContext('2d');
    activityChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'System Activity',
                data: [12, 19, 3, 5, 2, 3, 10],
                borderColor: '#00ff88',
                backgroundColor: 'rgba(0, 255, 136, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8892b0' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#8892b0' }
                }
            }
        }
    });
}

function startSSE() {
    // Server-Sent Events for live system info
    const evtSource = new EventSource(`${API_BASE}/stream/sysinfo`);
    
    evtSource.onmessage = function(e) {
        const data = JSON.parse(e.data);
        if(data.error) return;

        // Update progress bars
        document.getElementById('prog-cpu').style.width = `${data.cpu_percent}%`;
        document.getElementById('val-cpu').textContent = `${data.cpu_percent}%`;
        
        document.getElementById('prog-ram').style.width = `${data.ram_percent}%`;
        document.getElementById('val-ram').textContent = `${data.ram_percent}% (${data.ram_used_gb}GB)`;
        
        document.getElementById('sidebar-uptime').textContent = `UP: ${data.uptime}`;
    };
    
    evtSource.onerror = function() {
        console.log("SSE disconnected, attempting to reconnect...");
    };
}

async function loadDashboardStats() {
    const data = await API.get('/dashboard/stats');
    if (!data) return;

    // Update top metrics
    document.getElementById('dash-scans').textContent = data.total_scans;
    document.getElementById('dash-vulns').textContent = data.total_vulnerabilities;
    document.getElementById('dash-paths').textContent = data.total_paths_found;
    document.getElementById('dash-bugs').textContent = data.total_bugs;

    // Update chart
    if (data.activity_by_day && data.activity_by_day.length > 0) {
        // Reverse to get chronological order
        const days = data.activity_by_day.reverse();
        activityChart.data.labels = days.map(d => {
            const date = new Date(d.day);
            return date.toLocaleDateString('en-US', { weekday: 'short' });
        });
        activityChart.data.datasets[0].data = days.map(d => d.count);
        activityChart.update();
    }

    // Update Recent Scans Table
    const tbody = document.querySelector('#recent-scans-table tbody');
    tbody.innerHTML = '';
    
    if (data.recent_scans && data.recent_scans.length > 0) {
        data.recent_scans.forEach(scan => {
            let riskClass = 'badge-low';
            let riskText = 'Low';
            
            if (scan.risk_score >= 9) { riskClass = 'badge-critical'; riskText = 'Critical'; }
            else if (scan.risk_score >= 7) { riskClass = 'badge-high'; riskText = 'High'; }
            else if (scan.risk_score >= 4) { riskClass = 'badge-medium'; riskText = 'Medium'; }

            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${scan.target}</td>
                <td><span class="badge ${riskClass}">${riskText} (${scan.risk_score})</span></td>
                <td style="color:#8892b0; font-size:11px;">${new Date(scan.created_at).toLocaleString()}</td>
            `;
            tbody.appendChild(tr);
        });
    } else {
        tbody.innerHTML = '<tr><td colspan="3" style="text-align:center; color:#8892b0;">No recent scans found</td></tr>';
    }
}
