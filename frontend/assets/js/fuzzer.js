document.addEventListener('DOMContentLoaded', () => {
    const btnFuzz = document.getElementById('btn-start-fuzz');

    btnFuzz.addEventListener('click', async () => {
        const target = document.getElementById('fuzz-target').value;
        const wordlist_type = document.getElementById('fuzz-wordlist').value;
        const extsStr = document.getElementById('fuzz-exts').value;
        const extensions = extsStr.split(',').map(e => e.trim());

        if(!target) return alert('Target is required');

        btnFuzz.disabled = true;
        btnFuzz.innerHTML = '<i class="ph ph-spinner ph-spin"></i> Fuzzing...';

        const tbody = document.querySelector('#fuzz-table tbody');
        tbody.innerHTML = '<tr><td colspan="3" style="text-align:center">Executing brute force...</td></tr>';
        document.getElementById('fuzz-count').textContent = 'Scanning...';

        const data = await API.post('/fuzzer', { target, wordlist_type, extensions });

        btnFuzz.disabled = false;
        btnFuzz.innerHTML = '<i class="ph ph-play"></i> Start Fuzzing';

        if(data && !data.error) {
            displayFuzzResults(data);
        }
    });
});

function displayFuzzResults(data) {
    document.getElementById('fuzz-count').textContent = `${data.found_count} paths found (${data.total_requests} reqs in ${data.duration}s)`;
    
    const tbody = document.querySelector('#fuzz-table tbody');
    tbody.innerHTML = '';
    
    if (data.discovered_paths.length === 0) {
        tbody.innerHTML = '<tr><td colspan="3" style="text-align:center">No accessible paths discovered.</td></tr>';
        return;
    }

    data.discovered_paths.forEach((p, idx) => {
        // Animation delay for cool effect
        setTimeout(() => {
            const tr = document.createElement('tr');
            tr.style.animation = `fadeIn 0.3s ease forwards`;
            
            let statusColor = 'var(--text-main)';
            if (p.status === 200) statusColor = 'var(--accent)';
            else if (p.status === 403) statusColor = 'var(--warning)';
            else if (p.status === 301 || p.status === 302) statusColor = 'var(--info)';
            else if (p.status === 500) statusColor = 'var(--danger)';

            let riskIcon = '';
            if (p.risk === 'Critical' || p.risk === 'High') {
                riskIcon = `<i class="ph ph-warning-circle text-danger" title="High Risk"></i> `;
            }

            tr.innerHTML = `
                <td style="color:${statusColor}; font-weight:bold;">${p.status}</td>
                <td>
                    ${riskIcon}
                    <a href="${p.url}" target="_blank" style="color:var(--text-main); text-decoration:none;">
                        ${p.path}
                    </a>
                </td>
                <td style="font-family:var(--font-mono); font-size:11px; color:var(--text-muted)">
                    ${formatBytes(p.size, 0)}
                </td>
            `;
            tbody.appendChild(tr);
        }, idx * 100); // 100ms stagger
    });
}
