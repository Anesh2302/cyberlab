document.addEventListener('DOMContentLoaded', () => {
    loadBugs();

    document.getElementById('btn-new-bug').addEventListener('click', () => {
        const target = prompt("Enter Target URL/IP:");
        if(!target) return;
        const title = prompt("Enter Vulnerability Title:");
        if(!title) return;
        
        API.post('/bugs', { target, title, severity: 'High' }).then(() => {
            loadBugs();
            if(window.loadDashboardStats) window.loadDashboardStats();
        });
    });
});

async function loadBugs() {
    const bugs = await API.get('/bugs');
    if(!bugs) return;

    const cols = {
        'pending': document.querySelector('#col-pending .kanban-items'),
        'found': document.querySelector('#col-found .kanban-items'),
        'reported': document.querySelector('#col-reported .kanban-items')
    };

    // Clear columns
    Object.values(cols).forEach(c => c.innerHTML = '');

    bugs.forEach(bug => {
        const card = document.createElement('div');
        card.className = 'bug-card';
        card.draggable = true;
        
        let sevColor = 'var(--accent)';
        if(bug.severity === 'Critical') sevColor = 'var(--danger)';
        if(bug.severity === 'High') sevColor = '#ff6b00';
        if(bug.severity === 'Medium') sevColor = 'var(--warning)';

        card.innerHTML = `
            <div class="bug-title">${bug.title}</div>
            <div style="font-size:12px; color:var(--text-muted); margin-bottom:10px;">${bug.target}</div>
            <div class="bug-meta">
                <span style="color:${sevColor}; font-weight:bold">${bug.severity}</span>
                <span style="color:var(--text-muted)">${bug.cve_ref || ''}</span>
            </div>
            ${bug.reward > 0 ? `<div class="mt-1 text-accent" style="font-size:11px; text-align:right">Bounty: $${bug.reward}</div>` : ''}
        `;

        // Very basic click-to-move for simulation (instead of full drag and drop)
        card.addEventListener('click', async () => {
            let nextStatus = 'found';
            if (bug.status === 'pending') nextStatus = 'found';
            else if (bug.status === 'found') nextStatus = 'reported';
            else nextStatus = 'pending'; // loop around

            card.style.opacity = '0.5';
            await API.post(`/bugs/${bug.id}`, { status: nextStatus }, { method: 'PATCH' }); // using post utility won't work for patch out of box, so let's do native fetch
            
            await fetch(`${API_BASE}/bugs/${bug.id}`, {
                method: 'PATCH',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({status: nextStatus})
            });
            
            loadBugs();
        });

        if(cols[bug.status]) {
            cols[bug.status].appendChild(card);
        } else {
            cols['pending'].appendChild(card); // fallback
        }
    });
}
