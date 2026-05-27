document.addEventListener('DOMContentLoaded', () => {
    // Navigation listener to load audit log when panel is shown
    document.querySelector('.nav-links li[data-target="audit"]').addEventListener('click', loadAuditLog);

    document.getElementById('btn-clear-audit').addEventListener('click', async () => {
        if(confirm("Are you sure you want to clear the system audit log?")) {
            await fetch(`${API_BASE}/audit/clear`, { method: 'DELETE' });
            loadAuditLog();
        }
    });
});

async function loadAuditLog() {
    const data = await API.get('/audit?per_page=100');
    if(!data || !data.logs) return;

    const tbody = document.querySelector('#audit-table tbody');
    tbody.innerHTML = '';

    if (data.logs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" style="text-align:center">Audit log is empty.</td></tr>';
        return;
    }

    data.logs.forEach(log => {
        const tr = document.createElement('tr');
        
        let sevColor = 'var(--text-main)';
        if(log.severity === 'CRITICAL') sevColor = 'var(--danger)';
        if(log.severity === 'WARNING') sevColor = 'var(--warning)';
        if(log.severity === 'INFO') sevColor = 'var(--info)';

        const time = new Date(log.created_at).toLocaleString();

        tr.innerHTML = `
            <td style="font-family:var(--font-mono); font-size:11px; color:var(--text-muted)">${time}</td>
            <td><span class="badge" style="background:rgba(255,255,255,0.1); border:1px solid rgba(255,255,255,0.2)">${log.module}</span></td>
            <td>
                <div style="font-weight:bold; color:var(--text-main)">${log.action}</div>
                ${log.details ? `<div style="font-size:11px; color:var(--text-muted); margin-top:4px;">${log.details}</div>` : ''}
            </td>
            <td><span style="color:${sevColor}; font-weight:bold; font-size:12px;">${log.severity}</span></td>
        `;
        tbody.appendChild(tr);
    });
}
