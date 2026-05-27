document.addEventListener('DOMContentLoaded', () => {
    const btnScan = document.getElementById('btn-start-scan');
    
    btnScan.addEventListener('click', async () => {
        const target = document.getElementById('recon-target').value;
        const port_range = document.getElementById('recon-ports').value;
        
        if(!target) return alert('Target is required');

        // UI Setup
        btnScan.disabled = true;
        document.getElementById('recon-progress-area').style.display = 'block';
        document.getElementById('recon-results-empty').style.display = 'block';
        document.getElementById('recon-results-content').style.display = 'none';
        document.getElementById('recon-result-badge').style.display = 'none';
        
        const bar = document.getElementById('recon-progress-bar');
        const pct = document.getElementById('recon-percent');
        const statTxt = document.getElementById('recon-status-text');
        
        statTxt.textContent = 'Initializing scan engine...';
        bar.style.width = '10%';
        pct.textContent = '10%';
        
        // Simulate progress visually
        let progress = 10;
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) progress = 90;
            bar.style.width = `${progress}%`;
            pct.textContent = `${Math.floor(progress)}%`;
            if(progress > 30) statTxt.textContent = 'Performing banner grabbing...';
            if(progress > 60) statTxt.textContent = 'Correlating CVEs...';
        }, 500);

        try {
            const data = await API.post('/scan', { target, port_range });
            
            clearInterval(interval);
            bar.style.width = '100%';
            pct.textContent = '100%';
            statTxt.textContent = 'Scan Complete';
            
            setTimeout(() => {
                displayReconResults(data);
                document.getElementById('recon-progress-area').style.display = 'none';
                btnScan.disabled = false;
                
                // Refresh dashboard stats implicitly
                if(window.loadDashboardStats) window.loadDashboardStats();
            }, 800);

        } catch (e) {
            clearInterval(interval);
            statTxt.textContent = 'Scan Failed';
            statTxt.classList.add('text-danger');
            btnScan.disabled = false;
        }
    });
});

function displayReconResults(data) {
    document.getElementById('recon-results-empty').style.display = 'none';
    document.getElementById('recon-results-content').style.display = 'block';
    
    // Header
    document.getElementById('res-target').textContent = data.target;
    document.getElementById('res-os').textContent = data.os_detection ? data.os_detection.name : 'Unknown';
    document.getElementById('res-ports-total').textContent = `${data.open_ports.length} Open`;

    // Badge
    const badge = document.getElementById('recon-result-badge');
    badge.style.display = 'inline-block';
    badge.textContent = `Risk: ${data.severity} (${data.risk_score})`;
    badge.className = `badge badge-${data.severity.toLowerCase()}`;

    // Table
    const tbody = document.querySelector('#recon-ports-table tbody');
    tbody.innerHTML = '';
    
    if (data.open_ports.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" style="text-align:center">No open ports found.</td></tr>';
        return;
    }

    data.open_ports.forEach(p => {
        const tr = document.createElement('tr');
        
        // CVE formatting
        let cvesHtml = '<span class="text-muted">None</span>';
        if (p.cves && p.cves.length > 0) {
            cvesHtml = p.cves.map(c => `
                <div style="margin-bottom:4px;">
                    <span class="badge badge-${c.severity.toLowerCase()}" style="font-size:9px;">${c.cve}</span>
                    <span style="font-size:11px; margin-left:5px;">${c.name}</span>
                </div>
            `).join('');
        }

        tr.innerHTML = `
            <td style="font-weight:bold; color:var(--accent)">${p.port}/tcp</td>
            <td>${p.service.toUpperCase()}<br><span style="font-size:10px; color:var(--text-muted)">${p.banner}</span></td>
            <td><span class="badge badge-info">OPEN</span></td>
            <td>${cvesHtml}</td>
        `;
        tbody.appendChild(tr);
    });
}
